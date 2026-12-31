import sys,pickle
sys.path.insert(0,'/tmp/claude-0/s/931191664923/scratchpad/sc')
import draw as Dr
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image
LOGO=Image.open('/tmp/claude-0/s/931191664923/scratchpad/pl/logo.png')
pages=pickle.load(open('/tmp/claude-0/s/931191664923/scratchpad/pl/pages.pkl','rb'))
out=sys.argv[1];only=[int(a) for a in sys.argv[2:]] if len(sys.argv)>2 else None
pdf=PdfPages(out) if out.endswith('.pdf') else None
for i,(pr,img,bb,sp) in enumerate(pages):
  if only and i not in only:continue
  f,ax=Dr.fig_for(*bb);Dr.render(ax,pr)
  for nm,x0,y0,x1,y1 in img:ax.imshow(LOGO,extent=(x0,x1,y0,y1),zorder=5,interpolation='bilinear')
  ax.set_xlim(bb[0],bb[2]);ax.set_ylim(bb[1],bb[3])
  if pdf:pdf.savefig(f)
  else:f.savefig(out.replace('.png',f'_{i}.png'),dpi=int(sys.argv[2]) if False else 60)
  plt.close(f)
if pdf:pdf.close()
