const ic=(n,s='',x='')=>`<i class="ic" style="-webkit-mask:url(node_modules/lucide-static/icons/${n}.svg) center/contain no-repeat;mask:url(node_modules/lucide-static/icons/${n}.svg) center/contain no-repeat;${s}" ${x}></i>`;
const av=(n,sz,on=1,x='')=>`<div class="av" style="width:${sz}px;height:${sz}px" ${x}><div class="ring ${on?'':'off'}"></div><img src="img/${n}.jpg"></div>`;
