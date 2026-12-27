"""Tính lại các con số trong bảng và lời văn của Chương 4 từ tệp kết quả gốc, rồi so với con số ghi trong báo cáo.

Chạy trong thư mục data/:  python3 kiem_chung/so_lieu_bang.py      (cần numpy)

Mỗi dòng ck(nhóm, nội dung, tệp nguồn, số trong báo cáo, số tính lại) là một phép so. Script này không dùng lại mã đã
sinh ra bảng và hình của báo cáo.
"""
import re
from pathlib import Path
note=lambda *a:None
import json,gzip,glob,math,os,csv
from collections import Counter,defaultdict
from statistics import median,fmean
import numpy as np
from math import comb
D=str(Path(__file__).resolve().parents[1])+"/"
def L(p):
    out=[]
    for f in sorted(glob.glob(D+p)):
        with (gzip.open if f.endswith("gz") else open)(f,"rt") as h: out+=[json.loads(l) for l in h if l.strip()]
    assert out,p
    return out
OUT=[]
def ck(sec,what,src,want,got):
    want,got=str(want),str(got); OUT.append((sec,what,src,want,got,"khớp" if want==got else "LỆCH"))
def ex(sec,what,src,got,want="(không có trong bản cũ)"): OUT.append((sec,what,src,want,str(got),"tính thêm"))
v=lambda x,d=1:f"{x:.{d}f}".replace(".",",")
pc=lambda x,q:float(np.percentile(x,q))
mc=lambda a,b:min(1.0,2*sum(comb(a+b,i) for i in range(min(a,b)+1))/2**(a+b))
P=lambda p:"<0,001" if p<.001 else v(p,3)
def w(rows,k="success"): return f"{sum(bool(r[k]) for r in rows)}/{len(rows)}"
def pair(A,B,k="success",key="seed"):
    a={r[key]:bool(k(r) if callable(k) else r[k]) for r in A}; b={r[key]:bool(k(r) if callable(k) else r[k]) for r in B}
    assert a.keys()==b.keys(),(len(a),len(b),len(a.keys()&b.keys()))
    return sum(a[x] and not b[x] for x in a),sum(b[x] and not a[x] for x in a)
def wil(k,n):
    z=1.959964;p=k/n;c=(p+z*z/2/n)/(1+z*z/n);h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n);return f"{100*max(0,c-h):.0f}-{100*(c+h):.0f}"
runs=json.load(open(D+"report_study/runs.json"))["rows"]
M="method_study/"
CI={"59/60":"91-100","60/60":"94-100","31/60":"39-64","0/60":"0-6","56/60":"84-97","26/60":"32-56"}
for n,e in [("pipeline_narrow","59/60 60/60 0,7 13,4"),("pipeline_wide","60/60 60/60 0,6 13,6"),("fixed_narrow","31/60 47/60 0,5 11,1"),("fixed_wide","0/60 0/60 - 10,9"),("plastic_wide","56/60 60/60 0,5 21,7"),("lab_wide","59/60 60/60 0,7 13,6"),("stack_wide","59/60 60/60 0,5 12,6"),("can_narrow","26/60 58/60 1,3 13,0")]:
    r=L(M+n+".jsonl"); ok=[x["place_err_m"]*100 for x in r if x["success"]]
    ck("So sánh",n+": đạt, nhấc, sai số đặt cm, giây",M+n,e,f"{w(r)} {w(r,'lifted')} {v(median(ok)) if ok else '-'} {v(median(x['seconds']['total'] for x in r))}")
    ck("So sánh",n+": KTC 95%",M+n,CI[e.split()[0]],wil(*map(int,w(r).split("/"))))
    if not n.startswith("fixed"): ex("Lần đầu",n+": đạt ngay lần đầu",M+n,f"{sum(x['success'] and x['attempts']==1 for x in r)}/{len(r)}","(chỉ có trong hình)")
vla=defaultdict(dict)
for r in runs:
    if r[0]=="SmolVLA": vla[r[1]][r[2]]=r[4]=="Đạt"
for k,e in [("SmolVLA v4, cảnh quen","28/60"),("SmolVLA v5, cảnh quen","11/60"),("SmolVLA v4, cảnh lạ","0/60"),("SmolVLA v5, cảnh lạ","0/60"),("SmolVLA v4, 5 nghìn bước, cảnh quen","1/30"),("SmolVLA v4, 40 nghìn bước, cảnh quen","6/30")]:
    ck("SmolVLA",k,"report_study/runs.json",e,f"{sum(vla[k].values())}/{len(vla[k])}")
sub=set(vla["SmolVLA v4, 5 nghìn bước, cảnh quen"])
ck("SmolVLA","v4 50 nghìn bước trên 30 cảnh đó","report_study/runs.json","12/30",f"{sum(vla['SmolVLA v4, cảnh quen'][s] for s in sub)}/{len(sub)}")
ex("SmolVLA","v4 sau 5, 10, 20, 30, 40 nghìn bước (trên 30)","report_study/runs.json",", ".join(str(sum(vla[f"SmolVLA v4, {k} nghìn bước, cảnh quen"].values())) for k in (5,10,20,30,40)),"(chỉ có trong hình)")
ps=[]
for scene,other,e in [("narrow","fixed","29 1"),("narrow","v4","31 0"),("wide","fixed","60 0"),("wide","v4","60 0")]:
    a={r["seed"]:r["success"] for r in L(M+f"pipeline_{scene}.jsonl")}
    b={r["seed"]:r["success"] for r in L(M+f"fixed_{scene}.jsonl")} if other=="fixed" else vla["SmolVLA v4, cảnh "+("quen" if scene=="narrow" else "lạ")]
    assert a.keys()==b.keys(); x,y=sum(a[s] and not b[s] for s in a),sum(b[s] and not a[s] for s in a); ps.append(mc(x,y))
    ck("So sánh",f"McNemar pipeline và {other}, {scene}: chỉ pipeline, chỉ bên kia",M,e,f"{x} {y}")
ck("So sánh","mọi p sau Holm < 0,001",M,"True",max(ps)*4<.001)
can=[r for r in L(M+"can_narrow.jsonl") if not r["success"]]
ck("So sánh","lon: số lượt hỏng, trong đó không còn thấy lon",M+"can_narrow","34 33",f"{len(can)} {sum(r['code']=='not_found' for r in can)}")
S="report_study/results/"
ab=L(S+"ablation.w*.jsonl"); A=lambda c:[r for r in ab if r["condition"]==c]
pa={}
for mat,exx in (("rubber",("59/60 0","49/60 0","44/60 16","1/60 59")),("plastic",("46/60 0","29/60 0","28/60 32","0/60 60"))):
    for c,e in zip(("full","no_retry","no_check","no_camera"),exx):
        r=A(f"{c}/{mat}"); ck("Thành phần",f"{c}/{mat}: đạt, báo nhầm",S+"ablation",e,f"{w(r)} {sum(bool(x['claimed']) and not x['success'] for x in r)}")
        if c!="full": pa[c,mat]=mc(*pair(A(f"full/{mat}"),r))
    ex("Lần đầu",f"full/{mat}: đạt ngay lần đầu",S+"ablation",f"{sum(x['success'] and x['attempts']==1 for x in A('full/'+mat))}/60")
prev=0;H={}
for i,(k,p) in enumerate(sorted(pa.items(),key=lambda t:t[1])): prev=max(prev,min(1,(6-i)*p));H[k]=prev
for k,e in ((("no_retry","rubber"),"0,007"),(("no_check","rubber"),"<0,001"),(("no_camera","rubber"),"<0,001"),(("no_retry","plastic"),"0,007"),(("no_check","plastic"),"0,006"),(("no_camera","plastic"),"<0,001")): ck("Thành phần",f"p Holm {k}",S+"ablation",e,P(H[k]))
for exx,name,vals in (("calibration","offset_mm",{0:"40/40 100",5:"40/40 100",10:"40/40 100",15:"32/40 92",20:"27/40 98",30:"21/40 60"}),("friction","friction",{.1:"0/40 0",.2:"9/40 75",.3:"11/40 75",.4:"33/40 100",.6:"39/40 100",.8:"40/40 100",1.0:"40/40 100"}),("mass","mass_kg",{.03:"6/30 100",.06:"30/30 100",.1:"29/30 100",.15:"22/30 87",.2:"2/30 33",.3:"2/30 37"})):
    r=L(S+exx+".w*.jsonl")
    for k,e in vals.items():
        s=[x for x in r if abs(x[name]-k)<1e-9]; ck("Độ bền",f"{exx} {k}: đạt, % nhấc được",S+exx,e,f"{w(s)} {100*fmean(x['lifted'] for x in s):.0f}")
pe=L("report_study/perception.jsonl"); note(Counter((r["look"],r["noise"]) for r in pe))
ck("Định vị","số phép đo","perception.jsonl","11200",len(pe))
q=[r for r in pe if abs(r["noise"]-1.5)<1e-9 or abs(r["noise"]-.0015)<1e-9]
for look,o,e in (("plain","red_cube","400/400 1,15 1,99 0,82"),("plain","blue_cube","400/400 1,10 2,01 0,80"),("plain","green_cube","400/400 1,10 2,19 0,83"),("plain","can","400/400 1,91 3,56"),("lab","red_cube","400/400 1,17 2,24 0,84"),("lab","blue_cube","400/400 1,32 2,43 0,83"),("lab","green_cube","400/400 1,32 2,40 0,80"),("lab","can","377/400 1,61 3,22")):
    s=[r for r in q if r["look"]==look and r["object"]==o]; f=[r for r in s if r["found"]]; d=[math.hypot(r["ex_mm"],r["ey_mm"]) for r in f]
    ck("Định vị",f"{look} {o}: thấy, trung vị, P95, góc","perception.jsonl",e,f"{len(f)}/{len(s)} {v(median(d),2)} {v(pc(d,95),2)}"+(f" {v(median(abs(r['yaw_deg']) for r in f),2)}" if o!="can" else ""))
for lk in ("plain","lab"):
  for no in sorted({r["noise"] for r in pe}):
    s=[r for r in pe if r["noise"]==no and r["look"]==lk]
    if s: ex("Định vị",f"{lk}, nhiễu {no}: % thấy khối, lon","perception.jsonl"," ".join(f"{100*fmean(r['found'] for r in s if (r['object']=='can')==c):.1f}" for c in (False,True)),"6 mm: trên 90; 12 mm: 55 và 19")
def verd(rows,sys_,cat=None):
    c=Counter(r[sys_]["verdict"] for r in rows if cat is None or r["category"]==cat); return f"{c['right']} ({c['wrong_action']})"
t=L("vlm_study/test.jsonl"); cats=list(dict.fromkeys(r["category"] for r in t)); note(Counter(r["category"] for r in t))
E5=dict(zip((200,201,240,320),("200 200 (0) 200 (0)","201 0 (0) 201 (0)","240 0 (0) 179 (1)","320 320 (0) 266 (54)")))
size={c:sum(r["category"]==c for r in t) for c in cats}; cats.sort(key=lambda c:size[c])
for c in cats: ck("Hiểu lệnh v6",c+": n, luật, luật+camera+VLM","vlm_study/test.jsonl",E5[size[c]],f"{size[c]} {verd(t,'parser',c)} {verd(t,'hybrid',c)}")
ck("Hiểu lệnh v6","tổng","vlm_study/test.jsonl","961 520 (0) 846 (55)",f"{len(t)} {verd(t,'parser')} {verd(t,'hybrid')}")
ck("Hiểu lệnh v6","giây trung vị khi tầng mới chạy","vlm_study/test.jsonl","0,42",v(median(r["hybrid"]["seconds"] for r in t if r["hybrid"]["source"]=="vlm"),2))
fs=sorted(os.listdir(D+"vlm_study/v7")); note(fs)
for TT,exx in (("A",("841 (53)","922 (5)")),("B",("481 (72)","498 (10)"))):
    for z,e in zip(("v6","v7"),exx):
        f=[x for x in fs if z in x and TT in x.replace(".jsonl","").replace(z,"")]
        if len(f)==1: g=L("vlm_study/v7/"+f[0]); ck("Hiểu lệnh v7",f"bộ {TT} {z}: tổng đúng (sai)","vlm_study/v7/"+f[0],e,verd(g,"hybrid"))
        else: note("??",TT,z,f)
for TT,exx in (("C",("125 54 33 125 0 0","360 210 65 52 44 224","240 156 84 120 6 114","725 420 182 297 50 338")),("A",("100 100 0 100 0 0","83 83 0 83 0 0","120 105 0 93 0 27","160 160 0 160 0 0","463 448 0 436 0 27")),("B",("37 15 2 37 0 0","100 73 0 82 0 18","160 160 0 160 0 0","297 248 2 279 0 18"))):
    a,b=L(f"round3/l1/v7_{TT}.jsonl.gz"),L(f"round3/l1/v8_{TT}.jsonl.gz")
    for c,e in zip([c for c in cats if any(r["category"]==c for r in a)]+[None],exx):
        x,y=(Counter(r["hybrid"]["verdict"] for r in z if c in (None,r["category"])) for z in (a,b))
        ck("Hiểu lệnh v7/v8",f"bộ {TT} {c or 'tổng'}: n, v7 đúng, sai, v8 đúng, sai, hỏi",f"round3/l1/*_{TT}",e,f"{sum(x.values())} {x['right']} {x['wrong_action']} {y['right']} {y['wrong_action']} {y['asks_right']+y['asks_wrong']}")
order=("right","asks_right","asks_wrong","wrong_refusal","wrong_action");W={}
for z in ("v8","v9"):
    W[z]={}
    for r in L(f"round3/l1_v9/{z}_kin.jsonl.gz"): W[z][r["text"]]=max(W[z].get(r["text"],"right"),r["verdict"],key=order.index)
kind={r["text"]:r["kind"] for r in L("round3/l1_v9/v9_kin.jsonl.gz")}
for k,e in (("thuong","36 4 0 14 5 17 0"),("vi_tri","24 0 2 9 7 8 0"),("mo_ta","24 1 2 12 5 7 0"),("khac","12 1 0 5 1 6 0"),("tu_choi","18 18 0 17 1 0 0"),("hoi_lai","6 0 0 4 0 2 0"),(None,"120 24 4 61 19 40 0")):
    x,y=(Counter(u for tx,u in W[z].items() if k in (None,kind[tx])) for z in ("v8","v9"))
    ck("Hiểu lệnh v9",f"câu kín {k or 'tổng'}: n, v8 đúng, sai, v9 đúng, hỏi, từ chối nhầm, sai","round3/l1_v9/*_kin",e,f"{sum(y.values())} {x['right']} {x['wrong_action']} {y['right']} {y['asks_right']+y['asks_wrong']} {y['wrong_refusal']} {y['wrong_action']}")
ck("Hiểu lệnh v9","v9 hỏi lại với cách hiểu đúng","round3/l1_v9","18",Counter(W["v9"].values())["asks_right"])
f=lambda u:(sum((W["v9"][x]==u) and (W["v8"][x]!=u) for x in kind),sum((W["v8"][x]==u) and (W["v9"][x]!=u) for x in kind))
ck("Hiểu lệnh v9","p đúng ngay; p làm sai (bản cũ ghi 0,12)","round3/l1_v9","<0,001 0,125",f"{P(mc(*f('right')))} {P(mc(*f('wrong_action')))}")
for TT,e in (("A","462/463"),("B","296/297"),("C","684/725")):
    g=[x.get("verdict") or x["hybrid"]["verdict"] for x in L(f"round3/l1_v9/v9_{TT}.jsonl.gz")]; ck("Hiểu lệnh v9",f"v9 bộ {TT}",f"round3/l1_v9/v9_{TT}",e,f"{g.count('right')}/{len(g)}")
mm=L("layer_study/results/multimodal.w0.jsonl"); g={c:w([r for r in mm if r["condition"]==c]) for c in {r["condition"] for r in mm}}; note(g)
ck("Hiểu lệnh v6","chạy trọn: vị trí, mô tả, không có","layer_study/multimodal","['12/12', '4/6', '9/12']",sorted(g.values()))
def sweep(rows):
    off={(r["seed"],i):m for r in rows if r["condition"]=="off" for i,m in enumerate(r["tried"])}; on={(r["seed"],i):m for r in rows if r["condition"]=="on" for i,m in enumerate(r["tried"])}
    c=Counter()
    for k in off.keys()&on.keys():
        if off[k]["result"]!="accepted": c["x"]+=1; continue
        c[bool(off[k]["disturbed"]),on[k]["result"]!="accepted"]+=1
    return f"{c[True,True]} {c[True,False]} {c[False,True]} {c[False,False]}"
ck("Vật cản","kiểm tra cũ: chạm-chặn, chạm-lọt, thừa, cho chạy","layer_study/obstacles","1 0 63 135",sweep(L("layer_study/results/obstacles.w*.jsonl")))
ck("Vật cản","kiểm tra mới, cảnh mới","obstacles_v2","2 0 50 146",sweep(L("obstacles_v2/results/obstacles_v2.w*.jsonl")))
def T(e): return [s for r in e["reports"] for s in r["layers"].get("trace",[])]
SL=("check_grasp","check_carry")
slip=lambda r:any(s["step"] in SL for s in T(r))
R={c:L(f"round3/test/results/{c}.jsonl.gz") for c in ("old","see","full","no")}
F=lambda rows,*f:[r for r in rows if r["family"] in f]
for fam,e in (("detour","13/40 36/40 <0,001 26 0 16"),("occupied","0/15 14/15 <0,001 0 0 38"),("covered","0/15 14/15 <0,001 0 0 36"),("hemmed","0/15 14/15 <0,001 0 0 30"),("plain","40/40 39/40 1,000 0 0 14")):
    o,n=F(R["old"],fam),F(R["full"],fam); ck("Bản 3",fam+": bản cũ, bản 3, p, va cũ, va 3, giây","round3/test",e,f"{w(o)} {w(n)} {P(mc(*pair(n,o,key='key')))} {sum(bool(r['hit']) for r in o)} {sum(bool(r['hit']) for r in n)} {median(r['seconds'] for r in n):.0f}")
z=pair(F(R["full"],"detour"),R["see"],key="key")
ck("Bản 3","tắt xử lý khi bị chặn; chỉ đủ, chỉ tắt; p","round3/test","29/40 9 2 0,065",f"{w(R['see'])} {z[0]} {z[1]} {P(mc(*z))}")
ck("Bản 3","đáp không; câu nêu mục tiêu; đổi một chữ","round3/test","30/30 17/18 29/30",f"{w(R['no'])} {w(F(R['full'],'goal'))} {w(F(R['full'],'word'))}")
dr=lambda r:any(s["step"]=="check_carry" for s in T(r))
ck("Bản 3","tổng lượt; bản 3 hỏng; hỏng sau tuột; rơi khi mang 3; cũ","round3/test","368 10 7 43/173 21/125",f"{sum(map(len,R.values()))} {sum(not r['success'] for r in R['full'])} {sum(slip(r) for r in R['full'] if not r['success'])} {sum(map(dr,R['full']))}/{len(R['full'])} {sum(map(dr,R['old']))}/{len(R['old'])}")
fd=lambda r:sum(bool(x["claimed"]) and not x["success"] for x in r)
ck("Bản 3","báo xong sai: bản cũ, bản 3","round3/test","9 0",f"{fd(R['old'])} {fd(R['full'])}")
dt=[s for r in R["full"] for s in T(r) if s["step"]=="detour"]
ck("Bản 3","đường vòng; trung vị ms","round3/test","71/71 12",f"{sum(s['outcome']=='ok' for s in dt)}/{len(dt)} {median(s['ms'] for s in dt if s.get('ms')):.0f}")
ez=[r["first_motion_s"] for r in F(R["full"],"plain","word") if r["first_motion_s"]]
ck("Bản 3","cử động đầu ở 70 cảnh: trung bình, P95","round3/test","0,58 0,59",f"{v(fmean(ez),2)} {v(pc(ez,95),2)}")
sl=L("round3/stop_latency.jsonl"); ck("An toàn","nút dừng khi rảnh, khi bận, lâu nhất (ms)","round3/stop_latency","365 369 375",f"{median(r['stop_ms'] for r in sl if not r['busy']):.0f} {median(r['stop_ms'] for r in sl if r['busy']):.0f} {max(r['stop_ms'] for r in sl):.0f}")
R1={c:L(f"round3/test31/results/{c}.jsonl.gz") for c in ("v3","full","see")}
six=("detour","occupied","covered","hemmed","plain","goal"); nine=six+("far","stack","slippery")
for f,e in [(("detour",),"53/60 56/60 0,508 26/60 18/60 0,152"),(("occupied",),"13/15 14/15 1,000 6/15 6/15 1,000"),(("covered",),"13/15 15/15 0,500 9/15 4/15 0,125"),(("hemmed",),"15/20 19/20 0,219 8/20 9/20 1,000"),(("plain",),"40/40 39/40 1,000 10/40 10/40 1,000"),(("goal",),"15/18 18/18 0,250 11/18 7/18 0,289"),(("far",),"0/30 30/30 <0,001 0/30 6/30 0,031"),(("stack",),"27/30 29/30 0,625 6/30 8/30 0,774"),(("slippery",),"26/30 17/30 0,022 15/30 26/30 0,003"),(six,"149/168 161/168 0,023 70/168 54/168 0,072"),(nine,"202/258 237/258 <0,001 91/258 94/258 0,842")]:
    o,n=F(R1["v3"],*f),F(R1["full"],*f)
    ck("Bản 3.1","+".join(f)+": đạt 3, 3.1, p, tuột 3, 3.1, p","round3/test31",e,f"{w(o)} {w(n)} {P(mc(*pair(n,o,key='key')))} {sum(map(slip,o))}/{len(o)} {sum(map(slip,n))}/{len(n)} {P(mc(*pair(n,o,slip,key='key')))}")
ck("Bản 3.1","tắt xử lý khi bị chặn; p","round3/test31","45/60 0,003",f"{w(R1['see'])} {P(mc(*pair(F(R1['full'],'detour'),R1['see'],key='key')))}")
for stp,e in (("check_grasp","36 17 0,004"),("check_carry","52 48")):
    g=lambda r:any(s["step"]==stp for s in T(r)); o,n=F(R1["v3"],*six),F(R1["full"],*six); ck("Bản 3.1",stp+": bản 3, 3.1","round3/test31",e,f"{sum(map(g,o))} {sum(map(g,n))}"+(f" {P(mc(*pair(n,o,g,key='key')))}" if stp=="check_grasp" else ""))
R2={(b,c):L(f"round3/test32/{b}/results/{c}.jsonl.gz") for b in ("hard","soft") for c in ("v31","full")}
hand={(r["bench"],r["condition"],r["key"]):r for r in json.load(open(D+"round3/test32/hand.json"))}
for b,c,e in (("hard","v31","244/258 77/258 14,2 / 21,4 0"),("hard","full","244/258 81/258 3,5 / 5,8 0"),("soft","v31","255/258 4/258 14,4 / 21,6 0"),("soft","full","257/258 9/258 3,6 / 5,5 0")):
    r=R2[b,c];h=[x["worst_mm"] for k,x in hand.items() if k[:2]==(b,c) and "worst_mm" in x]
    ck("Bản 3.2",f"{b} {c}: đạt, tuột, lệch trung vị/P90 mm, va","round3/test32, hand.json",e,f"{w(r)} {sum(map(slip,r))}/{len(r)} {v(pc(h,50))} / {v(pc(h,90))} {sum(bool(x['hit']) for x in r)}")
for b,e in (("hard","0,747"),("soft","0,125")): ck("Bản 3.2",f"p tuột {b}","round3/test32",e,P(mc(*pair(R2[b,'full'],R2[b,'v31'],slip,key='key'))))
o,n=F(R2['hard','v31'],'slippery'),F(R2['hard','full'],'slippery')
ck("Bản 3.2","khối trơn, mô hình cũ: 3.2, 3.1, p","round3/test32/hard","18/30 23/30 0,227",f"{w(n)} {w(o)} {P(mc(*pair(n,o,key='key')))}")
def faults(r):
    o=set()
    for s in T(r):
        if (s["step"],s["outcome"])==("program","motion_refused"): o.add("refused")
        elif s["step"] in ("detour","lean") and s["outcome"]=="blocked": o.add("no_way")
        elif s["step"] in ("check_grasp","check_carry","check_place") and s["outcome"]!="ok": o.add(s["step"])
    for rep in r["reports"]:
        for l in rep["events"]:
            if l.startswith("lập lại kế hoạch"): o.add("cleared")
            if "Không thấy" in l: o.add("not_seen")
    return o
for b,e in (("soft","171/171 79/80 2/3 20/21 9/9 0/0 1/1 86/87"),("hard","118/118 77/79 5/7 20/22 29/42 53/62 7/8 126/140")):
    r=[(faults(x),x) for x in R2[b,"full"]]; g=[w([x for f,x in r if not f])]+[w([x for f,x in r if k in f]) for k in ("refused","no_way","cleared","check_grasp","check_carry","check_place")]+[w([x for f,x in r if f])]
    ck("Phục hồi",b+": sạch, từ chối, hết đường, dời, gắp hụt, rơi, đặt lệch, có lỗi","round3/test32/"+b,e," ".join(g))
C={(b,c):L(f"round3/testcan/{b}/results/{c}.jsonl.gz") for b in ("hard","soft","rim") for c in ("v31","full")}
hc={(r["bench"],r["condition"],r["key"]):r for r in json.load(open(D+"round3/testcan/hand.json"))}
for b,c,e in (("hard","v31","7/60 19/60 40,9 / 49,9"),("hard","full","7/60 13/60 4,6 / 6,7"),("soft","v31","25/60 31/60 41,3 / 56,2"),("soft","full","52/60 0/60 6,8 / 9,2"),("rim","v31","32/60 29/60 41,6 / 55,5"),("rim","full","60/60 0/60 6,9 / 9,0")):
    r=C[b,c];h=[x["worst_mm"] for k,x in hc.items() if k[:2]==(b,c) and "worst_mm" in x]; ck("Lon",f"{b} {c}: đạt, tuột, lệch mm","round3/testcan, hand.json",e,f"{w(r)} {sum(map(slip,r))}/60 {v(pc(h,50))} / {v(pc(h,90))}")
O={b:L(f"round3/testcan_old/{b}/results/old.jsonl.gz") for b in ("asis","hard","rim")}
sc={s["key"]:s for s in json.load(gzip.open(glob.glob(D+"round3/testcan/*/scenes.json.gz")[0]))}
near=lambda r:math.hypot(*next(o["pos"] for o in sc[r["key"]]["objects"] if o["id"]=="Can")[:2])<.45
nf=lambda rows:f"{w([r for r in rows if near(r)])} {w([r for r in rows if not near(r)])}"
ck("Lon","bản đầu: asis, hard, rim","round3/testcan_old","11/60 12/60 24/60"," ".join(w(O[b]) for b in O))
ck("Lon","bản đầu gần, xa: asis; hard; rim","round3/testcan_old","11/30 0/30; 12/30 0/30; 24/30 0/30","; ".join(nf(O[b]) for b in O))
ck("Lon","3.1 gần, xa: hard; rim","round3/testcan","7/30 0/30; 26/30 6/30",nf(C["hard","v31"])+"; "+nf(C["rim","v31"]))
ck("Lon","3.2 gần, xa: hard; rim","round3/testcan","1/30 6/30; 30/30 30/30",nf(C["hard","full"])+"; "+nf(C["rim","full"]))
rk=list(csv.DictReader(open(D+"round3/testcan_old/rocking.csv"))); note(rk[0],len(rk)); note(Counter(tuple(list(r.values())[:1]+list(r.values())[-1:]) for r in rk).most_common(12))
N={c:L(f"round3/test33/soft/results/{c}.jsonl.gz")+L(f"round3/test33/can/results/{c}.jsonl.gz") for c in ("v32","full")}
for c in N:
    for r in N[c]: r["done"]=bool(r["success"] and r["let_go"])
G={"khối":lambda r:r["family"] not in ("can","hold"),"lon":lambda r:r["family"]=="can","hold":lambda r:r["family"]=="hold"}
for g,e in (("khối",("257/258 0,84 16,3 0","256/258 0,16 14,4 0")),("lon",("58/60 5,61 20,1 0","59/60 0,17 13,7 0")),("hold",("22/40 2,99 18,6 1","40/40 0,16 14,5 0"))):
    for c,x in zip(("v32","full"),e):
        r=list(filter(G[g],N[c])); ck("Bản 3.3",f"{g} {c}: đạt, cử động đầu, cả lượt, va","round3/test33",x,f"{w(r,'done')} {v(median(q['first_motion_s'] for q in r if q['first_motion_s'] is not None),2)} {v(median(q['seconds'] for q in r))} {sum(bool(q['hit']) for q in r)}")
ck("Bản 3.3","p ở nhóm giữ vật","round3/test33","<0,001",P(mc(*pair(list(filter(G['hold'],N['full'])),list(filter(G['hold'],N['v32'])),"done",key="key"))))
a={r["key"]:r for r in N["full"]};b={r["key"]:r for r in N["v32"]}
for g,f,e in (("lon","first_motion_s","0,17 5,54 -5,36"),("lon","seconds","13,70 20,06 -6,61"),("khối","seconds","14,37 16,32 -1,66")):
    z=[(a[k][f],b[k][f]) for k in a if G[g](a[k]) and a[k]["done"] and b[k]["done"] and a[k][f] is not None and b[k][f] is not None]; ck("Bản 3.3",f"{g} {f}: 3.3, 3.2, hiệu ghép cặp","round3/test33",e,f"{v(median(x for x,_ in z),2)} {v(median(y for _,y in z),2)} {v(median(x-y for x,y in z),2)}")
def tries(r):
    o=[]
    for s in T(r):
        if s["step"]=="plans" and s.get("kind")=="pick" and any(p["verdict"]=="chosen" for p in s["plans"]): o.append(1)
        elif s["step"] in SL and o: o[-1]=0
    return o
tu={(r["bench"],r["key"]):r for r in json.load(open(D+"round3/test33/turn.json")) if r["condition"]=="full"}
for g,b_,e in (("khối","soft","341/348 3,5 1,2 0,38 0,04"),("lon","can","59/60 6,9 2,0 0,52 0,06")):
    r=list(filter(G[g],N["full"]));k=[x for q in r for x in tries(q)];h=[tu[b_,q["key"]] for q in r if "worst_mm" in tu.get((b_,q["key"]),{})]
    sp=lambda p:median(sum(m["seconds"].get(p,0) for m in q["reports"]) for q in r)
    ck("Tám chỉ số",f"{g}: lần gắp, lệch mm, lệch độ, nhìn s, tính s","round3/test33, turn.json",e,f"{sum(k)}/{len(k)} {v(median(x['worst_mm'] for x in h))} {v(median(x['worst_deg'] for x in h))} {v(sp('perception'),2)} {v(sp('planning'),2)}")
retry=lambda r:any(s["layer"]=="skill" and s["step"]=="retry" for s in T(r))
for lab,rows,k in [(f"bản 3.3 {g}",list(filter(G[g],N["full"])),"done") for g in G]+[(f"bản 3.2 {g} (cùng cảnh)",list(filter(G[g],N["v32"])),"done") for g in G]+[(f"bản {n} {b}",R2[b,c],"success") for n,c in (("3.1","v31"),("3.2","full")) for b in ("soft","hard")]+[(f"bản {n} lon, rim",C["rim",c],"success") for n,c in (("3.1","v31"),("3.2","full"))]:
    ex("Lần đầu",lab+": đạt không cần thử lại; đạt cuối cùng","nhật ký tầng kỹ năng",f"{sum(bool(r[k]) and not retry(r) for r in rows)}/{len(rows)}; {w(rows,k)}")
note("số bước thử lại nhiều nhất trong một lượt 3.3:",max(sum(s["layer"]=="skill" and s["step"]=="retry" for s in T(r)) for r in N["full"]))
g0=L(S+"workspace.w*.jsonl");dist=lambda r:round(math.hypot(*(r.get("at") or map(float,r["condition"].split(",")))),6)
band=lambda rows:" ".join(w([r for r in rows if lo<dist(r)<=hi]) for lo,hi in ((-1,.48),(.48,.62),(.62,9)))
for n,p,e in (("bản đầu",g0,"152/154 72/86 20/24"),("bản 3",L("round3/workspace_on_v3/*.gz"),"151/154 0/86 0/24"),("bản 3.1",L("round3/workspace_on/*.gz"),"151/154 86/86 0/24")): ck("Vùng làm việc",n+": tới 48, 48-62, trên 62 cm","round3/workspace*, report_study",e,band(p))
ck("Vùng làm việc","bản 3 tắt kiểm tra vật cản, trên 48 cm","round3/workspace_v3","88/110",w([r for r in L("round3/workspace_v3/*.gz") if dist(r)>.48]))
a0={r["key"]:r["success"] for r in g0};a1={r["key"]:r["success"] for r in L("round3/workspace_on/*.gz")}; assert a0.keys()==a1.keys()
ck("Vùng làm việc","tổng: bản đầu, bản 3.1, p","như trên","244/264 237/264 0,34",f"{sum(a0.values())}/264 {sum(a1.values())}/264 {v(mc(sum(a0[k] and not a1[k] for k in a0),sum(a1[k] and not a0[k] for k in a0)),2)}")
ik=[q for r in L(S+"ik.w*.jsonl") for q in r["asked"]]; ck("Vùng làm việc","động học ngược: trung vị ms, sai số lớn nhất mm",S+"ik","2,6 0,10",f"{v(median(q['ms'] for q in ik))} {v(1000*max(q['pos_err_m'] for q in ik if q['ok']),2)}"); note("IK hỏi",len(ik))
rows=[r for n in ("ablation","friction","repeat","workspace","calibration") for r in L(S+n+".w*.jsonl") if r["success"] and r.get("goals") and r["eyes"]=="camera" and not r["offset_mm"] and r["friction"]>=.8]
d=[math.hypot(r["goals"][0]["dx_mm"],r["goals"][0]["dy_mm"]) for r in rows]; ck("Đặt","số lượt, trung vị, P95 mm",S,"606 7,0 23,9",f"{len(d)} {v(median(d))} {v(pc(d,95))}")
rp=L(S+"repeat.w*.jsonl"); sd=sorted({r["seed"] for r in rp}); ck("Lặp lại","ba cảnh",S+"repeat","30/30 30/30 30/30"," ".join(w([r for r in rp if r["seed"]==s]) for s in sd))
ex("Lần đầu","lặp lại: đạt ngay lần đầu ở từng cảnh",S+"repeat"," ".join(f"{sum(r['success'] and r['attempts']==1 for r in rp if r['seed']==s)}/30" for s in sd),"(chỉ có trong hình)")
lg=L(S+"long.w*.jsonl"); lt=lambda k:[r for r in lg if r["task"]==k]; ck("Nhiều bước","tháp, chia, giây",S+"long","31/40 38/40 47 49",f"{w(lt('tower'))} {w(lt('sort'))} {median(r['seconds']['total'] for r in lt('tower')):.0f} {median(r['seconds']['total'] for r in lt('sort')):.0f}")
st=L(S+"stop.w*.jsonl")
for k,e in (("hold","30/30 432 1204 19,0 73,1 30"),("estop","27/30 592 1418 9,4 34,7 30")):
    r=[x for x in st if x["task"]==k]; ck("An toàn",k+": đạt, trung vị ms, max ms, trung vị mm, max mm, nhận lệnh",S+"stop",e,f"{w(r)} {1000*median(x['stop_s'] for x in r):.0f} {1000*max(x['stop_s'] for x in r):.0f} {v(median(x['travel_mm'] for x in r))} {v(max(x['travel_mm'] for x in r))} {sum(x['engaged'] for x in r)}")
fz=[t for r in L(S+"fuzz.w*.jsonl") for t in r["tried"]]; ck("An toàn","đích bị chặn; đầu kẹp thấp nhất mm",S+"fuzz","94/300 37,7",f"{sum(t['result']!='accepted' for t in fz)}/{len(fz)} {v(1000*min(t['min_tool_z'] for t in fz if t['result']=='accepted' and t['min_tool_z'] is not None))}")
rf=L(S+"refuse.w*.jsonl")
for k,e in (("missing","15/15 0,31"),("occupied","15/15 0,04"),("too_far","15/15 0,16"),("not_understood","15/15 0,00")):
    r=[x for x in rf if x["task"]==k]; ck("An toàn","từ chối "+k,S+"refuse",e,f"{w(r)} {v(median(x['seconds']['total'] for x in r),2)}")
r=[x for x in L("estop_load/new/*.jsonl") if x["carried"]]; ck("An toàn","dừng khẩn cấp khi mang vật, bản sửa: rơi; hạ thêm mm ở lượt còn giữ khối","estop_load/new","10/59 0,04",f"{sum(bool(x['lost']) for x in r)}/{len(r)} {v(median(x['sink_after_release_mm'] for x in r if x['sink_after_release_mm'] is not None and not x['lost']),2)}")
es=json.load(open(D+"estop_load/summary.json")); ck("An toàn","bản ban đầu: rơi, hạ mm, p (từ tệp tổng hợp)","estop_load/summary.json","5/59 19,2 0,23",f"{es['old']['lost']}/{es['old']['carried']} {v(es['old']['sink_median_mm'])} {v(es['paired']['kept']['p'],2)}")
note([(r.get("bias_mm"),r.get("response"),r.get("success"),r.get("n")) for r in L("refusal_study/v3_result.jsonl")])
ck("Tổng","số lượt trong bảng","report_study/runs.json","6892",len(runs))
allr=[x for z in [*R.values(),*R1.values(),*R2.values(),*C.values()] for x in z]
ck("Tổng","lượt đạt ở phần 7, 8, 10, 11 (mẫu số của 16/1912)","round3",1912,sum(r["success"] for r in allr)-sum(r["success"] for r in R["no"])); note("lượt",len(allr),"có let_go",sum("let_go" in x for x in allr))

# bước thử lại vì sao
note(Counter(s.get("after") for r in N["full"] for s in T(r) if s["step"]=="retry"),Counter(s.get("after") for r in R2["hard","full"] for s in T(r) if s["step"]=="retry"))
# dừng khẩn khi mang vật
r=[x for x in L("estop_load/new/*.jsonl")]; k=[x for x in r if x["carried"] and not x["lost"]]
note("sink kept",median(x["sink_after_release_mm"] for x in k),"all",median(x["sink_after_release_mm"] for x in r if x.get("sink_after_release_mm") is not None),"carried",median(x["sink_after_release_mm"] for x in r if x["carried"] and x["sink_after_release_mm"] is not None),len(k))
# v6/v7 theo nhóm
exp={"A":{"thuong":"200 200 (0) 200 (0)","khong_gian":"195 195 (0) 195 (0)","ngu_nghia":"240 177 (2) 207 (5)","tu_choi":"320 269 (51) 320 (0)"},"B":{"khong_gian":"93 78 (9) 41 (9)","ngu_nghia":"200 146 (0) 137 (1)","tu_choi":"320 257 (63) 320 (0)"}}
for TT in exp:
    g6,g7=L(f"vlm_study/v7/v6_{TT}.jsonl"),L(f"vlm_study/v7/v7_{TT}.jsonl")
    for c,e in exp[TT].items(): ck("Hiểu lệnh v7",f"bộ {TT} {c}: n, v6, v7","vlm_study/v7",e,f"{sum(x['category']==c for x in g6)} {verd(g6,'hybrid',c)} {verd(g7,'hybrid',c)}")
# cảnh cũ, kiểm tra mới
off=[x for x in L("layer_study/results/obstacles.w*.jsonl") if x["condition"]=="off"]; on=[x for x in L("obstacles_v2/results/obstacles_dev.w0.jsonl")]
note(Counter(x["condition"] for x in on)); ck("Vật cản","cảnh cũ, kiểm tra mới","obstacles_v2/obstacles_dev","1 0 49 149",sweep(off+[x for x in on if x["condition"]=="on"]))
for p in ("push_demo/results/push.w0.jsonl","obstacles_v2/results/push_v2.w0.jsonl"):
    q=L(p); note(p,json.dumps(q[0],ensure_ascii=False)[:300]); note([(x["condition"],x.get("success"),[ (t.get("result","")[:10],bool(t.get("disturbed"))) for t in x.get("tried",[])]) for x in q])
# bản 3: cử động đầu nhóm khác, định vị
m=[fmean(r["first_motion_s"] for r in F(R["full"],f) if r["first_motion_s"]) for f in ("detour","occupied","covered","hemmed","goal")]; ck("Bản 3","cử động đầu, trung bình các nhóm khác: thấp nhất, cao nhất","round3/test","0,61 2,09",f"{v(min(m),2)} {v(max(m),2)}")
S0={s["key"]:s for s in json.load(gzip.open(D+"round3/test/scenes.json.gz"))}; er=[]
for r in F(R["full"],"plain","word"):
    ev=[x if isinstance(x,str) else x[1] for x in r.get("events") or r["reports"][0]["events"]]
    z=next((re.search(r"thấy .* ở \((-?[\d.]+), (-?[\d.]+)\)",x) for x in ev if x.startswith("thấy")),None)
    i={"red_cube":"Cube_Red","blue_cube":"Cube_Blue","green_cube":"Cube_Green"}[r["goals"][0]["object"]]; tr=next(o["pos"] for o in S0[r["key"]]["objects"] if o["id"]==i)
    if z: er.append(1000*math.dist((float(z[1]),float(z[2])),tr[:2]))
ck("Bản 3","định vị trước khi gắp: trung bình, P95 mm","round3/test","1,0 1,8",f"{v(fmean(er))} {v(pc(er,95))}")
ck("Lon","lắc: đổ, còn lắc, đứng yên theo 4 mô phỏng","testcan_old/rocking.csv","95 0 157; 0 122 130; 0 67 185; 0 0 252","; ".join(f"{sum(a>45 for a in A_)} {sum(.5<a<=45 for a in A_)} {sum(a<=.5 for a in A_)}" for A_ in ([float(x["còn nghiêng sau 6 giây (độ)"]) for x in rk if x["mô phỏng"]==mm_] for mm_ in dict.fromkeys(x["mô phỏng"] for x in rk))))
# lệch chỗ đặt
def eh(r): return fmean(1000*g["error_m"] for g in r["goals"])
for b_,c_,e in (("soft","v31","5,7 / 10,0"),("soft","full","3,2 / 8,4"),("hard","v31","6,7 / 16,4"),("hard","full","4,6 / 13,8")):
    q=[eh(r) for r in R2[b_,c_] if r["success"]]; ck("Bản 3.2",f"lệch chỗ đặt {b_} {c_} (lượt đạt)","round3/test32",e,f"{v(pc(q,50))} / {v(pc(q,90))}")
for (b_,c_),e in {("hard","v31"):"5,8 / 16,8",("hard","full"):"3,5 / 4,2",("soft","v31"):"11,3 / 15,9",("soft","full"):"3,8 / 5,6",("rim","v31"):"10,7 / 15,1",("rim","full"):"3,8 / 5,4"}.items():
    q=[eh(r) for r in C[b_,c_] if r["success"]]; ck("Lon",f"lệch chỗ đặt {b_} {c_}","round3/testcan",e,f"{v(pc(q,50))} / {v(pc(q,90))}")
kh={k[2]:x["worst_mm"] for k,x in hand.items() if k[:2]==("soft","full") and "worst_mm" in x};kv={k[2]:x["worst_mm"] for k,x in hand.items() if k[:2]==("soft","v31") and "worst_mm" in x};co=kh.keys()&kv.keys()
ck("Bản 3.2","đệm đàn hồi: số cảnh 3.2 lệch ít hơn","hand.json","256/257",f"{sum(kh[k]<kv[k] for k in co)}/{len(co)}")
# thời gian P95, số lượt 3.3 khối
for g in ("khối","lon"):
    r=list(filter(G[g],N["full"])); ex("Tám chỉ số",f"{g}: P95 cả lượt, P95 cử động đầu (s)","round3/test33",f"{v(pc([x['seconds'] for x in r],95))} {v(pc([x['first_motion_s'] for x in r if x['first_motion_s'] is not None],95),2)}")
ck("Tổng","lượt đạt không tính nhóm đáp không","round3","1912",sum(r["success"] for r in allr)-sum(r["success"] for r in R["no"]))
# các tỉ lệ còn lại trong lời văn
full=A("full/rubber")+A("full/plastic"); nc=A("no_check/rubber")+A("no_check/plastic"); wrong=lambda q:f"{sum(bool(x['claimed']) and not x['success'] for x in q)}/{len(q)}"
ck("Báo nhầm","đủ thành phần; bỏ kiểm tra",S+"ablation","0/120 48/120",f"{wrong(full)} {wrong(nc)}")
ck("Báo nhầm","camera lệch 15 mm; xếp tháp",S,"1/40 2/40",f"{wrong([x for x in L(S+'calibration.w*.jsonl') if abs(x['offset_mm']-15)<1e-9])} {wrong([x for x in L(S+'long.w*.jsonl') if x['condition']=='tower'])}")
old,new=F(R["old"],"occupied","covered","hemmed"),F(R["full"],"occupied","covered","hemmed")
ck("Bản 3","ba tình huống chỗ đặt, đè, kẹp: bản cũ, bản 3; bản cũ xê dịch vật khác, báo nhầm","round3/test","0/45 42/45 26/125 9",f"{w(old)} {w(new)} {sum(bool(x['hit']) for x in R['old'])}/{len(R['old'])} {sum(bool(x['claimed']) and not x['success'] for x in R['old'])}")
nh={c:[x for x in N[c] if x["family"]!="hold"] for c in N}
ck("Bản 3.3","318 cảnh không có hai câu lệnh: 3.2, 3.3, xê dịch vật khác (3.3)","round3/test33","315/318 315/318 0/318",f"{w(nh['v32'])} {w(nh['full'])} {sum(bool(x['hit']) for x in nh['full'])}/{len(nh['full'])}")
hold=lambda c,can:[x for x in N[c] if x["family"]=="hold" and any(g["object"]=="can" for g in x["goals"])==can]
ck("Bản 3.3","giữ giữa hai câu: lon 3.2, khối 3.2, khối 3.3","round3/test33","2/20 20/20 20/20",f"{w(hold('v32',True))} {w(hold('v32',False))} {w(hold('full',False))}")
u,k9=W["v9"],kind; act=[t for t in u if k9[t] not in ("tu_choi","hoi_lai")]; oth=[t for t in u if t not in act]; good=lambda q:f"{sum(u[t]=='right' for t in q)}/{len(q)}"
ck("Hiểu lệnh v9","câu yêu cầu hành động; câu phải từ chối hoặc hỏi lại; cả bộ; từ chối nhầm","round3/l1_v9","40/96 21/24 61/120 40/120",f"{good(act)} {good(oth)} {good(list(u))} {sum(x=='wrong_refusal' for x in u.values())}/{len(u)}")
lab=[x for x in pe if x["look"]=="lab" and x["object"]=="can" and (abs(x["noise"]-1.5)<1e-9 or abs(x["noise"]-.0015)<1e-9)]
ck("Định vị","lon trong phòng lab bị sót","perception.jsonl","23/400",f"{sum(not x['found'] for x in lab)}/{len(lab)}")
rt=Counter(s.get("after") for r in N["full"] for s in T(r) if s["step"]=="retry")
ck("Bản 3.3","bước thử lại do đường bị chặn; do gắp hụt hoặc rơi","round3/test33","33/43 8",f"{rt['blocked']}/{sum(rt.values())} {rt['grasp_failed']+rt['dropped']}")
sm=defaultdict(list)
for r in L("smolvla/luot.jsonl"): sm[r["set"]].append(r)
ck("SmolVLA","v4 và v5, cảnh lạ, ảnh phòng lab; v5, ảnh đơn giản, lần thử nhỏ","smolvla/luot.jsonl","0/35 0/34 1/12"," ".join(w(sm[k]) for k in ("v4, cảnh lạ, ảnh phòng lab","v5, cảnh lạ, ảnh phòng lab","v5, cảnh lạ, ảnh đơn giản, lần thử nhỏ")))
ck("SmolVLA","nhấc được: v4 quen, v4 lạ, v5 quen, v5 lạ","smolvla/luot.jsonl","44/60 1/60 17/60 0/60"," ".join(w(sm[k],"lifted") for k in ("v4, 50 nghìn bước, cảnh quen","v4, 50 nghìn bước, cảnh lạ","v5, cảnh quen","v5, cảnh lạ")))
rq=L("refusal_study/v3_result.jsonl"); ck("SmolVLA","bốn cách xử lý khi bị từ chối: chờ, lọc rộng, lọc theo quãng phanh, lọc theo bàn","refusal_study/v3_result.jsonl (tệp tổng hợp)","77 76 83 84",f"{' '.join(str(next(x['success'] for x in rq if x.get('response')==k and x['bias_mm']==5)) for k in ('hold','wide','brake','filter'))}")
ck("TN18","lệnh trong Phụ lục A.3","round3/test33/soft","296/298",w(L("round3/test33/soft/results/full.jsonl.gz")))
bad=[o for o in OUT if o[5]=="LỆCH"]; n=Counter(o[5] for o in OUT)
print("| Nhóm | Nội dung | Tệp nguồn | Trong báo cáo | Tính lại | Kết quả |\n|---|---|---|---|---|---|")
for o in OUT:
    if o[5]!="tính thêm": print("| "+" | ".join(x.replace("|","/") for x in map(str,o))+" |")
print(f"\nKẾT QUẢ: {n['khớp']} phép so khớp, {len(bad)} lệch.")
