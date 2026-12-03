from PIL import Image,ImageDraw;import glob,sys
fs=sorted(glob.glob('stickers/[0-9]*.png'))
cols=6;rows=(len(fs)+cols-1)//cols
W=Image.new('RGB',(cols*380,rows*330),(155,181,214))
for i,f in enumerate(fs):
  im=Image.open(f);r,c=divmod(i,cols);W.paste(im,(c*380+5,r*330+5),im)
W.save(sys.argv[1] if len(sys.argv)>1 else 'sheet.png')
