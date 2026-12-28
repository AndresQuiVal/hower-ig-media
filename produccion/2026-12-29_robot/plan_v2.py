import json
R=1.05;P=.05
S=[(0,4.157,'Tres pasos para usar la IA|en tu MLM|sin sonar a robot.',.32),
(4.453,7.55,'¿Sabes por qué se nota|cuando un mensaje|lo escribió la IA?',.25),
(8.078,9.248,'Porque solo le pediste',.12),
(9.498,11.445,'«escríbeme un mensaje|para un prospecto»,',.2),
(11.875,15.513,'y te dio uno que,|simplemente,|no abre conversaciones.',.5),
(16.097,18.6,'Vamos a solucionarlo|en 3 pasos simples:',.4),
(18.972,19.404,'Uno, enséñale',.15),(19.595,21.055,'Uno, enséñale|cómo hablas.',.3),
(21.527,24.439,'Pega tres mensajes|que hayas escrito tú|y pídele:',.15),
(24.785,26.612,'«Escribe con|este mismo tono».',.55),
(27.188,27.617,'Dos, dale',.15),(27.949,30.009,'Dos, dale|un dato real|de tu prospecto.',.25),
(30.37,30.907,'Por ejemplo:',.15),(31.207,33.796,'«Laura acaba de abrir|una cuenta de repostería».',.45),
(34.05,35.195,'Y un punto extra:',.12),(35.561,38.894,'pega también una captura|de pantalla de su perfil|de Instagram,',.15),
(39.034,42.376,'para que la IA|vea sus fotos|y tenga más contexto.',.55),
(42.821,43.32,'Y tres, ponle límites:',.15),(43.701,44.619,'Y tres, ponle límites:',.2),
(44.903,46.451,'«Máximo dos líneas,',.12),(46.607,49.516,'sin hablar de mi negocio|y con una pregunta al final».',.5),
(49.898,50.824,'Y te queda algo así:',.3),(51.31,51.906,'«Hola, Laura.',.15),
(52.279,54.453,'Vi que acabas de abrir|tu cuenta de repostería.',.2),(54.823,55.916,'¿Qué es lo que|más te piden?».',.7),
(56.49,58.593,'Ese mensaje|ya no suena a robot,',.15),(58.803,59.743,'suena a ti.',.75),
(60.282,61.122,'Comenta ROBOT',.12),(61.252,62.765,'y te envío|el prompt completo,',.1),(62.958,64.7,'listo para copiar y pegar.',2.0)]
# anclas: inicio de cada subtítulo en la voz v2 (tiempo original)
A={0: [1.62, 2.76], 1: [5.6, 6.5], 3: [10.52], 4: [13.1, 14.18], 5: [17.1], 7: [20.14], 8: [22.54, 23.68], 9: [25.58], 11: [28.18, 29.06], 13: [32.36], 15: [36.66, 37.98], 16: [39.74, 40.76], 20: [47.82], 23: [53.14], 24: [55.2], 25: [57.16], 28: [61.76]}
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
