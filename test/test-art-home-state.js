'use strict';
var assert = require('assert'), fs = require('fs'), path = require('path'), os = require('os');
var art = require('../server/lib/art');
var dir = path.join(os.tmpdir(), 'art-home-state-' + process.pid);
fs.mkdirSync(dir);
try {
  fs.mkdirSync(path.join(dir, 'art-pictures'));
  fs.writeFileSync(path.join(dir, 'art-pictures/0123456789abcdef.jpg'), 'JPEG');
  fs.writeFileSync(path.join(dir, 'art-pictures/0123456789abcdef.json'), JSON.stringify({title:'Painting',artist:'Artist',description:'Full description',credit:'Museum'}));
  art.init({stateDir:dir});
  var selected;
  art.next(function (r) { selected = r; });
  assert(selected.ok);
  var full = art.status(), compact = art.status('home');
  assert.deepStrictEqual(compact, {ok:true,settings:full.settings,current:full.current});
  assert(full.pictures.length === 1 && full.labels['0123456789abcdef']);
  assert.strictEqual(art.status('invalid').pictures.length, 1, 'unknown view retains dashboard behavior');
  var original = fs.readdirSync, scans = 0;
  fs.readdirSync = function () { scans++; return original.apply(fs, arguments); };
  try { art.status('home'); } finally { fs.readdirSync = original; }
  assert.strictEqual(scans, 0, 'Home resumes without scanning all uploaded files');
  compact.settings.seconds = 3600;
  assert.notStrictEqual(art.status('home').settings.seconds, 3600, 'settings remain a detached copy');
  art.init({stateDir:dir});
  assert.strictEqual(art.status('home').current, null, 'cold start has no invented current picture');
} finally {
  fs.readdirSync(dir+'/art-pictures').forEach(function (f) { fs.unlinkSync(dir+'/art-pictures/'+f); });
  fs.rmdirSync(dir+'/art-pictures'); fs.rmdirSync(dir);
}
console.log('PASS compact Home state, current metadata, dashboard compatibility, no directory scan and cold start');

var media = require('../server/lib/routes-media'), seen = [], replies = [];
media.init({config:{allowControl:true}, fromTV:function(){return false;}, artModule:{status:function(view){seen.push(view);return view === 'home' ? {ok:true,current:null,settings:{seconds:15}} : {ok:true,pictures:['one']};}}, send:function(res,status,body){replies.push([status,JSON.parse(body)]);}});
media.handleAudioAndMediaRoute({method:'GET'}, {}, {query:{view:'home'}}, '/api/art', false);
media.handleAudioAndMediaRoute({method:'GET'}, {}, {query:{}}, '/api/art', false);
media.handleAudioAndMediaRoute({method:'GET'}, {}, {query:{view:'unknown'}}, '/api/art', false);
assert.deepStrictEqual(seen, ['home',undefined,undefined]);
assert.strictEqual(replies[0][1].pictures, undefined);
assert.deepStrictEqual(replies[1][1].pictures, ['one']);
assert.strictEqual(replies[0][1].writable, true);
console.log('PASS compact route selection and unchanged dashboard response');

var variants = [];
media.init({artModule:{image:function(id,variant){variants.push(variant);return '/tmp/synthetic-art.jpg';}},sendIconFile:function(req,res,file,cb){}});
['home','glass','thumb','unknown'].forEach(function(variant){media.handleAudioAndMediaRoute({method:'GET'}, {}, {query:{id:'p-abcdef123456',variant:variant}}, '/api/art/image', false);});
assert.deepStrictEqual(variants,['home','glass','thumb',null]);
console.log('PASS home, glass, thumbnail variants and unknown variant fallback');

var tokenReplies = [];
media.init({config:{token:'synthetic-secret'},fromTV:function(){return false;},carriesToken:function(){return false;},artModule:{next:function(cb){cb({ok:true,id:'p-abcdef123456'});}},send:function(res,code,body){tokenReplies.push(JSON.parse(body));}});
media.handleAudioAndMediaRoute({method:'GET'}, {}, {query:{}}, '/api/art/next', false);
assert.strictEqual(tokenReplies[0].image.indexOf('synthetic-secret'),-1,'password-only art response does not disclose the token');
console.log('PASS art next response token disclosure guard');

var launcherSource = require('fs').readFileSync(require('path').join(__dirname,'../launcher/index.html'),'utf8');
assert.ok(launcherSource.indexOf('if(info.mustCredit&&info.credit)') !== -1,'required Home credits are displayed');
assert.ok(launcherSource.indexOf("required.textContent=info.credit") !== -1,'credit uses text content');
assert.ok(launcherSource.indexOf("glassURL='';el('glassStyle').textContent=''") !== -1,'failed glass clears previous image');
console.log('PASS required Home credits and failed-glass cleanup');

assert.ok(launcherSource.indexOf("title.style.display=info.title?'':'none'") !== -1,'credit-only art has no empty title pill');
