// node pack_glb.mjs <in.glb> <out.glb> [webp quality, 0 = keep the PNGs]   (17 Dec 2026; run by 3d-test/build.py when an original model changes)
// Needs npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp (run it from that folder).
// Vertex positions are left exact (not quantized): quantizing them moved the transform of unskinned parts (Held_hood got a new parent).
// Smaller model file, same parts: WebP textures, vertex data quantized and packed with meshopt. Nothing is removed,
// merged or renamed (no prune / dedupe), so the game's look-ups by name keep working.
import {NodeIO, PropertyType} from '@gltf-transform/core';
import {ALL_EXTENSIONS, EXTMeshoptCompression} from '@gltf-transform/extensions';
import {reorder, quantize, textureCompress, prune, dedup} from '@gltf-transform/functions';
import {MeshoptEncoder, MeshoptDecoder} from 'meshoptimizer';
import sharp from 'sharp';
import fs from 'fs';
const [src, out, q = '85'] = process.argv.slice(2);
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder});
const doc = await io.read(src);
doc.setLogger({debug(){}, info(){}, warn(m){ if (!/TEXCOORD/.test(m)) console.log('warn', m); }, error(m){ console.log('error', m); }});
const steps = [];
if (+q) steps.push(textureCompress({encoder: sharp, targetFormat: 'webp', quality: +q, effort: 80}));
steps.push(reorder({encoder: MeshoptEncoder, level: 'medium', cleanup: false}), quantize({cleanup: false, pattern: /^(?!POSITION)/, patternTargets: /^(?!POSITION)/}),
  // tidy only the raw number arrays: drop the ones nothing uses any more, share identical ones. Meshes, nodes, materials stay.
  dedup({propertyTypes: [PropertyType.ACCESSOR]}), prune({propertyTypes: [PropertyType.ACCESSOR], keepAttributes: true, keepIndices: true, keepLeaves: true, keepSolidTextures: true}));
await doc.transform(...steps);
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method: EXTMeshoptCompression.EncoderMethod.QUANTIZE});
await io.write(out, doc);
console.log(src.split('/').pop(), (fs.statSync(src).size / 1e6).toFixed(2), 'MB ->', (fs.statSync(out).size / 1e6).toFixed(2), 'MB');
