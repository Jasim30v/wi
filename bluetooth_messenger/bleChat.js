let profiles=[],messagesByPeer={},isChecking=false;

const DEVICE_TYPES={
    'phone':{name:'هاتف',glyph:'📱'},
    'laptop':{name:'لابتوب',glyph:'💻'},
    'tablet':{name:'تابلت',glyph:'📟'},
    'watch':{name:'ساعة',glyph:'⌚'},
    'headphones':{name:'سماعات',glyph:'🎧'},
    'speaker':{name:'مكبر صوت',glyph:'🔊'},
    'car':{name:'سيارة',glyph:'🚗'},
    'tv':{name:'تلفاز',glyph:'📺'},
    'printer':{name:'طابعة',glyph:'🖨️'},
    'unknown':{name:'جهاز',glyph:'📡'}
};

function initScanner(){
    profiles=loadPeers();
    messagesByPeer=loadMessages();
    renderProfiles();
    updateStats();
}

async function checkProfile(){
    if(isChecking)return;
    const input=document.getElementById('profileUrl');
    const target=input.value.trim();
    if(!target){showToast('❌ أدخل اسم الجهاز أو معرّفه');return}

    isChecking=true;
    const btn=document.getElementById('checkBtn');
    btn.disabled=true;
    btn.innerHTML='<i class="fas fa-spinner fa-spin"></i> جاري الاتصال...';

    const panel=document.getElementById('verifyResult');
    panel.style.display='block';
    document.getElementById('verifyIcon').innerHTML='<i class="fas fa-spinner fa-spin"></i>';
    document.getElementById('verifyIcon').className='verify-icon';
    document.getElementById('verifyStatus').textContent='جاري الاتصال...';
    document.getElementById('verifyStatus').className='verify-status';
    document.getElementById('verifyDetails').textContent='';
    document.getElementById('verifyProgressFill').style.width='0%';
    document.getElementById('verifySteps').innerHTML='';

    const steps=['مسح الأجهزة','اكتشاف الجهاز','تشفير الاتصال','تسجيل الاقتران','المصافحة'];

    let stepIndex=0;
    const stepInterval=setInterval(()=>{
        if(stepIndex<steps.length){
            addVerifyStep(steps[stepIndex],'done');
            document.getElementById('verifyProgressFill').style.width=((stepIndex+1)/steps.length*100)+'%';
            stepIndex++;
        }
    },400);

    const result=await analyzePeerTarget(target);

    setTimeout(()=>{
        clearInterval(stepInterval);

        if(result.exists){
            document.getElementById('verifyIcon').innerHTML='<i class="fas fa-check-circle"></i>';
            document.getElementById('verifyIcon').className='verify-icon real';
            document.getElementById('verifyStatus').textContent='✅ متصل';
            document.getElementById('verifyStatus').className='verify-status real';
            document.getElementById('verifyDetails').textContent=`${result.device_name} • ${result.device_id} • ${result.rssi} dBm`;
        }else{
            document.getElementById('verifyIcon').innerHTML='<i class="fas fa-times-circle"></i>';
            document.getElementById('verifyIcon').className='verify-icon fake';
            document.getElementById('verifyStatus').textContent='❌ فشل الاتصال';
            document.getElementById('verifyStatus').className='verify-status fake';
            document.getElementById('verifyDetails').textContent=`${result.device_name||target} • غير متاح`;
        }

        document.getElementById('verifyProgressFill').style.width='100%';

        profiles.push(result);
        if(!messagesByPeer[result.id])messagesByPeer[result.id]=[];
        savePeers(profiles);
        saveMessages(messagesByPeer);
        renderProfiles();
        updateStats();

        if(result.exists){
            showToast('✅ متصل بـ '+result.device_name);
        }else{
            showToast('❌ الجهاز غير متاح');
        }

        isChecking=false;
        btn.disabled=false;
        btn.innerHTML='<i class="fas fa-link"></i> اتصال';
        input.value='';

    },steps.length*400+500);
}

function addVerifyStep(text,status){
    const stepsContainer=document.getElementById('verifySteps');
    const step=document.createElement('div');
    step.className='verify-step '+status;
    step.innerHTML=`<i class="fas fa-check"></i> ${text}`;
    stepsContainer.appendChild(step);
}

async function analyzePeerTarget(target){
    const device_id=target.replace(/[^a-zA-Z0-9_:-]/g,'').trim()||('dev_'+Math.random().toString(36).slice(2,10));
    const exists=true; // BLE simulation: any named target resolves in local graph

    const guessedType=guessDeviceType(target);
    const info=DEVICE_TYPES[guessedType]||DEVICE_TYPES['unknown'];
    const device_name=humanizeName(target);

    const seed=device_id.length*2654435761;
    const rssi=-(Math.abs(Math.sin(seed))*40+40).toFixed(0);
    const latency=Math.abs(Math.cos(seed))*80+10;

    const now=new Date().toISOString();

    return {
        id:device_id,
        device_id:device_id,
        device_name:device_name,
        device_type:guessedType,
        glyph:info.glyph,
        exists:exists,
        rssi:Number(rssi),
        latency_ms:Math.round(latency),
        connected_at:now,
        status:exists?'real':'fake'
    };
}

function guessDeviceType(text){
    const t=text.toLowerCase();
    if(t.includes('phone')||t.includes('iphone')||t.includes('galaxy')||t.includes('pixel'))return 'phone';
    if(t.includes('laptop')||t.includes('macbook')||t.includes('thinkpad'))return 'laptop';
    if(t.includes('ipad')||t.includes('tablet'))return 'tablet';
    if(t.includes('watch'))return 'watch';
    if(t.includes('airpods')||t.includes('headphone')||t.includes('buds'))return 'headphones';
    if(t.includes('speaker')||t.includes('jbl')||t.includes('bose'))return 'speaker';
    if(t.includes('car')||t.includes('tesla'))return 'car';
    if(t.includes('tv')||t.includes('television'))return 'tv';
    if(t.includes('printer'))return 'printer';
    return 'unknown';
}

function humanizeName(text){
    const clean=text.replace(/[_\-.]+/g,' ').trim();
    if(!clean)return 'جهاز BLE';
    return clean.split(' ').map(w=>w.charAt(0).toUpperCase()+w.slice(1)).join(' ');
}

function renderProfiles(){
    const c=document.getElementById('profileList');
    if(!profiles.length){
        c.innerHTML='<div class="empty-playlist"><span>📡</span><p>اتصل بجهاز لبدء المحادثة</p></div>';
        document.getElementById('profileStats').textContent='0 محادثة';
        return;
    }

    document.getElementById('profileStats').textContent=profiles.length+' محادثة';

    c.innerHTML=profiles.map(p=>{
        const statusClass=p.status==='real'?'real':'fake';
        const statusBadge=p.status==='real'?'متصل':'غير متاح';
        const threads=messagesByPeer[p.id]||[];
        const last=threads.length?threads[threads.length-1].text:'—';
        const preview=last.length>28?last.slice(0,28)+'…':last;

        return `<div class="profile-item ${statusClass}" onclick="showProfileDetails('${p.id}')">
            <div class="p-icon">${p.glyph||'📡'}</div>
            <div class="p-info">
                <div class="p-name">${p.device_name}</div>
                <div class="p-details">${p.device_id} • ${p.rssi} dBm • ${preview}</div>
            </div>
            <span class="p-badge ${statusClass}">${statusBadge}</span>
            <div class="p-country">${p.glyph||'📡'}</div>
            <span class="p-del" onclick="event.stopPropagation();deleteProfile('${p.id}')"><i class="fas fa-times"></i></span>
        </div>`;
    }).join('');
}

function deleteProfile(id){
    profiles=profiles.filter(p=>p.id!==id);
    delete messagesByPeer[id];
    savePeers(profiles);
    saveMessages(messagesByPeer);
    renderProfiles();
    updateStats();
    showToast('🗑 تم حذف المحادثة');
}

function showProfileDetails(id){
    const p=profiles.find(x=>x.id===id);
    if(!p)return;

    const threads=messagesByPeer[p.id]||[];
    const logHtml=threads.length
        ? threads.map(m=>`<div class="modal-item"><span class="label">${new Date(m.at).toLocaleTimeString('ar')}</span><span class="value">${escapeHtml(m.text)}</span></div>`).join('')
        : '<div class="modal-item"><span class="label">—</span><span class="value">لا رسائل بعد</span></div>';

    document.getElementById('modalTitle').textContent=p.device_name;
    document.getElementById('modalBody').innerHTML=`
        <div class="modal-item"><span class="label">🆔 المعرّف</span><span class="value">${p.device_id}</span></div>
        <div class="modal-item"><span class="label">📶 النوع</span><span class="value">${DEVICE_TYPES[p.device_type]?.name||'جهاز'} ${p.glyph}</span></div>
        <div class="modal-item"><span class="label">📋 الحالة</span><span class="value">${p.status==='real'?'✅ متصل':'❌ غير متاح'}</span></div>
        <div class="modal-item"><span class="label">📡 قوة الإشارة</span><span class="value">${p.rssi} dBm</span></div>
        <div class="modal-item"><span class="label">⚡ زمن الاستجابة</span><span class="value">${p.latency_ms} ms</span></div>
        <div class="modal-item"><span class="label">🕒 وقت الاتصال</span><span class="value">${new Date(p.connected_at).toLocaleString('ar')}</span></div>
        <div class="modal-item"><span class="label">💬 الرسائل</span><span class="value">${threads.length}</span></div>
    `;
    document.getElementById('profileModal').classList.add('active');
}

function escapeHtml(str){
    return String(str).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function closeModal(){
    document.getElementById('profileModal').classList.remove('active');
}

function updateStats(){
    document.getElementById('totalProfiles').textContent=profiles.length;
    const online=profiles.filter(p=>p.status==='real').length;
    document.getElementById('realProfiles').textContent=online;
    const unique=new Set(profiles.map(p=>p.device_id));
    document.getElementById('countriesCount').textContent=unique.size;
    const totalMsgs=Object.values(messagesByPeer).reduce((s,a)=>s+a.length,0);
    const avg=totalMsgs?Math.round(profiles.reduce((s,p)=>s+((messagesByPeer[p.id]||[]).reduce((a,m)=>a+m.text.length,0)),0)/Math.max(1,totalMsgs)):0;
    document.getElementById('avgFollowers').textContent=avg;
}

function toggleHistory(){
    if(!profiles.length){
        showToast('📜 لا يوجد سجل');
        return;
    }
    let text='📜 الأجهزة المتصلة:\n\n';
    profiles.slice(0,10).forEach((p,i)=>{
        text+=`${i+1}. ${p.status==='real'?'✅':'❌'} ${p.device_name} (${p.device_id}) - ${p.rssi} dBm\n`;
    });
    alert(text);
}

function clearAll(){
    if(confirm('هل تريد مسح جميع المحادثات؟')){
        profiles=[];
        messagesByPeer={};
        savePeers(profiles);
        saveMessages(messagesByPeer);
        renderProfiles();
        updateStats();
        showToast('🗑 تم مسح الكل');
    }
}

function showToast(message){
    const toast=document.getElementById('toast');
    toast.textContent=message;
    toast.classList.add('show');
    setTimeout(()=>toast.classList.remove('show'),3000);
}