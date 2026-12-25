'use strict';
var assert = require('assert');
var fs = require('fs');
var os = require('os');
var path = require('path');
var art = require('../server/lib/art');
var dir = fs.mkdtempSync(path.join(os.tmpdir(), 'art-derivatives-'));
var id = 'abcdef123456';
try {
  ['art-pictures','art-home-pictures','art-glass-pictures','art-thumbnails'].forEach(function (name) {
    fs.mkdirSync(path.join(dir,name));fs.writeFileSync(path.join(dir,name,id+'.jpg'), name);
  });
  art.init({stateDir:dir});
  assert.strictEqual(art.image('p-'+id,'thumb'),path.join(dir,'art-thumbnails',id+'.jpg'));
  assert.strictEqual(art.image('p-'+id,'glass'),path.join(dir,'art-glass-pictures',id+'.jpg'));
  assert.strictEqual(art.image('p-'+id,'home'),path.join(dir,'art-home-pictures',id+'.jpg'));
  fs.unlinkSync(path.join(dir,'art-thumbnails',id+'.jpg'));
  assert.strictEqual(art.image('p-'+id,'thumb'),path.join(dir,'art-pictures',id+'.jpg'));
  fs.writeFileSync(path.join(dir,'art-thumbnails',id+'.jpg'),'thumb');
  var result;art.remove(id,function(r){result=r;});
  assert.strictEqual(result.ok,true);
  ['art-pictures','art-home-pictures','art-glass-pictures','art-thumbnails'].forEach(function(name){assert.strictEqual(fs.existsSync(path.join(dir,name,id+'.jpg')),false);});
  assert.strictEqual(art.image('p-'+id,'thumb'),null);
} finally {
  fs.readdirSync(dir).forEach(function(name){var p=path.join(dir,name);if(fs.statSync(p).isDirectory()){fs.readdirSync(p).forEach(function(file){fs.unlinkSync(path.join(p,file));});fs.rmdirSync(p);}else fs.unlinkSync(p);});fs.rmdirSync(dir);
}
console.log('PASS artwork derivative lookup, thumbnail fallback and removal');
