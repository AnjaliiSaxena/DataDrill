window.supabase={createClient:()=>{let cb,sess=JSON.parse(localStorage.getItem('mocksess')||'null');
 const set=(u,ev)=>{sess=u?{user:u}:null;localStorage.setItem('mocksess',JSON.stringify(sess));cb(ev,sess)};
 const wrap=async p=>{const r=await p;return r.error?{error:{message:r.error},data:null}:{data:r.data,error:null}};
 return {auth:{onAuthStateChange(f){cb=f;setTimeout(()=>cb('INITIAL_SESSION',sess),10)},
   async signUp({email,password}){const r=await window.pyAuth('signup',email,password);if(r.error)return {error:{message:r.error}};set(r.user,'SIGNED_IN');return {data:{session:sess},error:null}},
   async signInWithPassword({email,password}){const r=await window.pyAuth('login',email,password);if(r.error)return {error:{message:r.error}};set(r.user,'SIGNED_IN');return {data:{},error:null}},
   async signOut(){set(null,'SIGNED_OUT')},async resetPasswordForEmail(){return {error:null}}},
  rpc:(n,a)=>wrap(window.pyRpc(sess.user.id,n,a||{})),
  from:()=>({upsert:r=>wrap(window.pyUpsert(sess.user.id,r)),select:()=>({eq:(c,v)=>({maybeSingle:()=>wrap(window.pyProfile(sess.user.id,v))})})})}}};
