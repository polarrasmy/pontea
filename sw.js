const C="pontea-v8";
const A=["./","./index.html","./HSK1-Flashcards.html","./HSK1-Living-Room.html","./HanGo-Scenes.html","./HanGo-Culture.html","./HanGo-Dashboard.html","./manifest.json","./icon-192.png","./icon-512.png"];
self.addEventListener("install",function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(A);}).then(function(){return self.skipWaiting();}));});
self.addEventListener("activate",function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==C;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener("fetch",function(e){
  if(e.request.method!=="GET")return;
  var refresh=fetch(e.request).then(function(response){
    if(response.status===200||response.type==="opaque"){
      var copy=response.clone();
      return caches.open(C).then(function(cache){return cache.put(e.request,copy);}).then(function(){return response;});
    }
    return response;
  });
  e.waitUntil(refresh.catch(function(){}));
  e.respondWith(caches.match(e.request).then(function(cached){
    if(cached)return cached;
    return refresh.catch(function(error){
      if(e.request.mode==="navigate")return caches.match("./index.html");
      throw error;
    });
  }));
});
