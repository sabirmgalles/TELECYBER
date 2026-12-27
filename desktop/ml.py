"""Usage: python ml.py <dossier des CSV CIC-IDS2017>"""
import sys,io,json,glob
from pathlib import Path
D=Path(__file__).parent; MODEL=D/"model.joblib"
def clean(df):
    import numpy as np
    df.columns=df.columns.str.strip()
    return df.replace([np.inf,-np.inf],np.nan).dropna()
def train(folder,out=D,frac=0.2):
    import pandas as pd,joblib
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import classification_report
    files=glob.glob(f"{folder}/*.csv")
    if not files: sys.exit("Aucun CSV trouvé")
    df=clean(pd.concat([pd.read_csv(f,encoding="latin-1",low_memory=False).sample(frac=frac,random_state=1) for f in files])).drop_duplicates()
    df=df[df.groupby("Label")["Label"].transform("size")>=10]
    X=df.drop(columns=["Label","Destination Port"],errors="ignore").select_dtypes("number");y=df["Label"]
    a,b,c,d=train_test_split(X,y,test_size=0.3,stratify=y,random_state=1)
    m=RandomForestClassifier(n_estimators=60,n_jobs=-1,class_weight="balanced",random_state=1).fit(a,c)
    p=m.predict(b)
    print(classification_report(d,p,digits=3,zero_division=0))
    (Path(out)/"metrics.json").write_text(json.dumps(classification_report(d,p,output_dict=True,zero_division=0),indent=1))
    joblib.dump((m,list(X.columns)),Path(out)/"model.joblib")
def predict(text,model=None):
    import pandas as pd,joblib
    model=model or MODEL
    if not model.exists(): raise ValueError("Entraînez d'abord le modèle : python ml.py <dossier>")
    m,cols=joblib.load(model)
    X=clean(pd.read_csv(io.StringIO(text)).drop(columns=[" Label","Label"],errors="ignore"))
    return [str(v) for v in m.predict(X[cols])]
if __name__=="__main__": train(sys.argv[1])
