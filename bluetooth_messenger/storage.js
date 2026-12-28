const KEYS={peers:'btm_peers',messages:'btm_messages'};
function saveData(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}}
function loadData(k,d=null){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}}
function savePeers(list){return saveData(KEYS.peers,list)}
function loadPeers(){return loadData(KEYS.peers,[])}
function saveMessages(map){return saveData(KEYS.messages,map)}
function loadMessages(){return loadData(KEYS.messages,{})}