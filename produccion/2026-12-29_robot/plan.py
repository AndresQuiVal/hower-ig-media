import json
R=1.14;P=.04
S=[(0,5.127,'Tres pasos para usar la IA|en tu MLM|sin sonar a robot.',.32),
(6.328,9.794,'¿Sabes por qué se nota|cuando un mensaje|lo escribió la IA?',.25),
(10.882,12.352,'Porque solo le pediste',.12),
(12.826,14.995,'«escríbeme un mensaje|para un prospecto»,',.2),
(15.841,19.685,'y te dio uno que,|simplemente,|no abre conversaciones.',.5),
(20.92,23.558,'Vamos a solucionarlo|en 3 pasos simples:',.4),
(24.836,25.169,'Uno, enséñale',.15),(25.694,27.346,'Uno, enséñale|cómo hablas.',.3),
(28.263,31.269,'Pega tres mensajes|que hayas escrito tú|y pídele:',.15),
(31.91,33.532,'«Escribe con|este mismo tono».',.55),
(34.985,35.43,'Dos, dale',.15),(36.008,38.06,'Dos, dale|un dato real|de tu prospecto.',.25),
(38.99,39.668,'Por ejemplo:',.15),(40.576,43.281,'«Laura acaba de abrir|una cuenta de repostería».',.45),
(44.56,45.532,'Y un punto extra:',.12),(46.119,49.565,'pega también una captura|de pantalla de su perfil|de Instagram,',.15),
(49.972,53.256,'para que la IA|vea sus fotos|y tenga más contexto.',.55),
(54.909,55.481,'Y tres, ponle límites:',.15),(56.035,56.988,'Y tres, ponle límites:',.2),
(57.709,59.211,'«Máximo dos líneas,',.12),(59.638,62.556,'sin hablar de mi negocio|y con una pregunta al final».',.5),
(63.961,65.032,'Y te queda algo así:',.3),(66.32,67.004,'«Hola, Laura.',.15),
(67.556,69.952,'Vi que acabas de abrir|tu cuenta de repostería.',.2),(70.691,72.057,'¿Qué es lo que|más te piden?».',.7),
(73.512,75.483,'Ese mensaje|ya no suena a robot,',.15),(75.849,76.785,'suena a ti.',.75),
(77.959,79.162,'Comenta ROBOT',.12),(79.592,81.215,'y te envío|el prompt completo,',.1),(81.49,82.95,'listo para copiar y pegar.',2.0)]
# anclas de whisper (tiempo original) donde el reparto por letras no basta
A={0:[2.16,3.2],1:[7.46,8.44],4:[16.80,17.9],8:[29.24,30.35],15:[47.38,48.7],16:[50.78,51.6]}
t=0;segs=[];caps=[]
for i,(a,b,tx,g) in enumerate(S):
    a0=max(0,a-P);b0=b+P;d=(b0-a0)/R
    segs.append(dict(i=i,a=a0,b=b0,t=round(t,3),e=round(t+d,3)))
    ch=tx.split('|')
    if i in A: cuts=[a]+A[i]+[b]
    elif i in(7,11): # primera parte ya dicha en el segmento anterior
        n=[len(c) for c in ch];n[0]=max(1,n[0]-5);s=sum(n);cuts=[a+(b-a)*sum(n[:k])/s for k in range(len(n)+1)]
    else:
        n=[len(c) for c in ch];s=sum(n);cuts=[a+(b-a)*sum(n[:k])/s for k in range(len(n)+1)]
    for k,c in enumerate(ch):
        ct=t+(cuts[k]-a0)/R
        if caps and caps[-1]['x']==c: continue
        caps.append(dict(x=c,t=round(ct,3)))
    t+=d+g
for k,c in enumerate(caps): c['e']=caps[k+1]['t'] if k+1<len(caps) else segs[-1]['e']+.3
json.dump(dict(R=R,segs=segs,caps=caps,dur=round(t,2)),open('plan.json','w'),ensure_ascii=False)
open('plan.js','w').write('const PLAN='+json.dumps(dict(segs=segs,caps=caps,dur=round(t,2)),ensure_ascii=False))
print(t);print([ (s['i'],s['t']) for s in segs])
