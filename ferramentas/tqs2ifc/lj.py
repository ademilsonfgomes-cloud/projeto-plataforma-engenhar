import json,re,sys
def load(f):
    s=open(f,encoding='latin1').read()
    s=re.sub(r'(?<![\w"])-?(nan|inf)\b','null',s)
    return json.loads(s,strict=False)
