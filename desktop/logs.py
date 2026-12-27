"""Journal du pare-feu Windows -> logs_reels.csv. Usage: python logs.py pfirewall.log"""
import sys,csv,collections
def convert(lines):
    sec=collections.Counter();drop=collections.Counter()
    for l in lines:
        f=l.split()
        if len(f)<8 or f[0].startswith("#") or not f[7].isdigit(): continue
        k=(f[4],f[5],f[7]);sec[k,f[0],f[1]]+=1;drop[k]+=f[2]=="DROP"
    peak=collections.Counter()
    for (k,*_),n in sec.items(): peak[k]=max(peak[k],n)
    return [[*k,n,drop[k]] for k,n in peak.items()]
if __name__=="__main__":
    rows=convert(open(sys.argv[1],encoding="utf-8",errors="ignore"))
    rows.sort(key=lambda r:(r[4],r[3]),reverse=True)
    with open("logs_reels.csv","w",newline="") as f: csv.writer(f).writerows([["src","dst","port","pps","fails"],*rows[:5000]])
    print(len(rows),"flux ; logs_reels.csv créé")
