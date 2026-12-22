from PIL import Image
s=Image.new('RGB',(2700,1296))
for j,w in enumerate(('rh','rr')):
  for k,n in enumerate(('side','q','close')): s.paste(Image.open(f'out/{w}_{n}.png').convert('RGB').resize((900,648)),(k*900,j*648))
s.save('out/ride.jpg',quality=92)
