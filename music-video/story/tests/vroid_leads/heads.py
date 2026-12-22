from PIL import Image
s=Image.new('RGB',(2100,1400))
for j,w in enumerate(('him','her')):
  for k,n in enumerate(('f','q','p')): s.paste(Image.open(f'out/{w}_{n}.png').convert('RGB').resize((700,700)),(k*700,j*700))
s.save('out/heads.jpg',quality=92)
