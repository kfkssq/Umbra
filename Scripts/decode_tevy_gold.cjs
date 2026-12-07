// Expand original CC0 model compression for Unreal import. Originals are never overwritten.
const fs=require('fs'),path=require('path'),zlib=require('zlib');
const root=path.resolve(__dirname,'..');
const BASIS=require(path.join(root,'Saved/GoldTools/basis_transcoder.cjs'));
const MeshoptDecoder=require(path.join(root,'Saved/GoldTools/meshopt_decoder.cjs'));
function crc(b){let c=0xffffffff;for(const n of b){c^=n;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0);}return (c^0xffffffff)>>>0;}
function chunk(name,data){const t=Buffer.from(name),n=Buffer.alloc(4),c=Buffer.alloc(4);n.writeUInt32BE(data.length);c.writeUInt32BE(crc(Buffer.concat([t,data])));return Buffer.concat([n,t,data,c]);}
function png(w,h,p){const header=Buffer.alloc(13);header.writeUInt32BE(w);header.writeUInt32BE(h,4);header[8]=8;header[9]=6;const rows=[];for(let y=0;y<h;y++)rows.push(Buffer.from([0]),Buffer.from(p.subarray(y*w*4,(y+1)*w*4)));return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',zlib.deflateSync(Buffer.concat(rows))),chunk('IEND',Buffer.alloc(0))]);}
(async()=>{
 const basis=await BASIS();basis.initializeBasis();await MeshoptDecoder.ready;
 for(const lod of [0,1]){
  const src=path.join(root,`SourceAssets/TevyGoldCoinPile/gold_coin_pile_lod${lod}.glb`),raw=fs.readFileSync(src),len=raw.readUInt32LE(12),j=JSON.parse(raw.subarray(20,20+len).toString()),bin=raw.subarray(28+len);
  const views=j.bufferViews.map(v=>{const e=v.extensions?.EXT_meshopt_compression;if(!e)return bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);const out=new Uint8Array(e.count*e.byteStride);MeshoptDecoder.decodeGltfBuffer(out,e.count,e.byteStride,bin.subarray(e.byteOffset||0,(e.byteOffset||0)+e.byteLength),e.mode,e.filter);return Buffer.from(out);});
  const parts=[],newViews=[];let offset=0;
  function add(b,stride){while(offset%4){parts.push(Buffer.from([0]));offset++;}const idx=newViews.length;newViews.push({buffer:0,byteOffset:offset,byteLength:b.length,...(stride?{byteStride:stride}:{})});parts.push(b);offset+=b.length;return idx;}
  for(const a of j.accessors){
   const components={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type],sizes={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},size=sizes[a.componentType],old=j.bufferViews[a.bufferView],view=views[a.bufferView],stride=old.byteStride||size*components;
   const output=Buffer.alloc(a.count*components*4),float=a.type!=='SCALAR';let minimum=Array(components).fill(Infinity),maximum=Array(components).fill(-Infinity);
   for(let i=0;i<a.count;i++)for(let k=0;k<components;k++){const p=(a.byteOffset||0)+i*stride+k*size;let v=({5120:()=>view.readInt8(p),5121:()=>view.readUInt8(p),5122:()=>view.readInt16LE(p),5123:()=>view.readUInt16LE(p),5125:()=>view.readUInt32LE(p),5126:()=>view.readFloatLE(p)})[a.componentType]();if(a.normalized){v=a.componentType===5120?Math.max(-1,v/127):a.componentType===5122?Math.max(-1,v/32767):v/(a.componentType===5121?255:65535);}if(float)output.writeFloatLE(v,(i*components+k)*4);else output.writeUInt32LE(v,(i*components+k)*4);minimum[k]=Math.min(minimum[k],v);maximum[k]=Math.max(maximum[k],v);}
   a.bufferView=add(output);a.byteOffset=0;a.componentType=float?5126:5125;delete a.normalized;if(a.min)a.min=minimum;if(a.max)a.max=maximum;
  }
  for(const image of j.images){const k=new basis.KTX2File(new Uint8Array(views[image.bufferView]));if(!k.isValid()||!k.startTranscoding())throw Error('Invalid KTX2');const w=k.getWidth(),h=k.getHeight(),pixels=new Uint8Array(k.getImageTranscodedSizeInBytes(0,0,0,13));if(!k.transcodeImage(pixels,0,0,0,13,0,-1,-1))throw Error('KTX2 decode failed');image.bufferView=add(png(w,h,pixels));image.mimeType='image/png';k.close();k.delete();}
  for(const t of j.textures){t.source=t.extensions.KHR_texture_basisu.source;delete t.extensions;}
  delete j.extensions;delete j.extensionsRequired;delete j.extensionsUsed;j.bufferViews=newViews;
  while(offset%4){parts.push(Buffer.from([0]));offset++;}j.buffers=[{byteLength:offset}];let json=Buffer.from(JSON.stringify(j));while(json.length%4)json=Buffer.concat([json,Buffer.from(' ')]);const data=Buffer.concat(parts),head=Buffer.alloc(20),bh=Buffer.alloc(8);head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(28+json.length+data.length,8);head.writeUInt32LE(json.length,12);head.writeUInt32LE(0x4e4f534a,16);bh.writeUInt32LE(data.length);bh.writeUInt32LE(0x004e4942,4);
  const dest=src.replace('.glb','_UE.glb');fs.writeFileSync(dest,Buffer.concat([head,json,bh,data]));console.log(dest);
 }
})().catch(e=>{console.error(e);process.exitCode=1;});

