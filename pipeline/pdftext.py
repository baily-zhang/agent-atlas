import json,sys,glob,os
import pymupdf as fitz
out={}
for f in sorted(glob.glob(sys.argv[1]+'/*.pdf')):
    doc=fitz.open(f);out[os.path.basename(f)]=[p.get_text() for p in doc]
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
