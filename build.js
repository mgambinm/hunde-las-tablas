import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
const engine=readFileSync(new URL('./src/engine.js',import.meta.url),'utf8').replace(/\bexport /g,'');
const app=readFileSync(new URL('./src/app.js',import.meta.url),'utf8').replace(/^import .*?;\n/,'');
const online=readFileSync(new URL('./src/online.js',import.meta.url),'utf8');
const css=readFileSync(new URL('./src/style.css',import.meta.url),'utf8');
const html=`<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#071d32"><title>Hunde las tablas · v0.3.4</title><style>${css}</style></head><body><div id="app"></div><noscript>Activa JavaScript para jugar.</noscript><script>(()=>{\n${engine}\n${app}\n${online}\nrender();\nif(restore()&&location.protocol!=='file:')resumeRemote();\n})();</script></body></html>`;
mkdirSync(new URL('./dist/',import.meta.url),{recursive:true});writeFileSync(new URL('./dist/index.html',import.meta.url),html);console.log('dist/index.html generado');
