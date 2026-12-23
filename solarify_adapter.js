// Solarify by TABARC-Code, MIT: https://github.com/TABARC-Code/Solarify
// The generator is supplied by a trusted local checkout. Project files are data only.
(function(root){
'use strict';
function convert(project, generator) {
  if (!project || project.app !== 'solarify' || project.version !== 1 || project.mode !== 'custom' || typeof project.link !== 'string' || project.link.length > 4096) throw Error('Expected a Solarify custom project, version 1.');
  const cfg = generator.decodeCfg(project.link);
  if (!cfg) throw Error('This Solarify checkout cannot read the project link.');
  const s = generator.generate(cfg);
  const bodyIds = new Set(s.bodies.map(b=>b.id));
  // Keep maps for generated bodies, moons included. No SVG or remote images.
  const maps = [], seen = new Set();
  if (!Array.isArray(project.maps ?? []) || (project.maps ?? []).length > 200) throw Error('Invalid project maps');
  for (const m of project.maps || []) {
    if (!m || !bodyIds.has(m.id)) continue;
    if (seen.has(m.id) || typeof m.data !== 'string' || m.data.length > 36*1024*1024 || !/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(m.data)) throw Error('Invalid or duplicate body map');
    seen.add(m.id); maps.push({id:m.id,data:m.data});
    if (maps.length > 64) throw Error('Too many survey maps');
  }
  return { app:'holo-solarify-system', version:3, name:s.name, link:project.link, epochJd:s.epochJd,
    star:s.star.label, ageGyr:s.ageGyr, hz:{inner:s.hz.inner,outer:s.hz.outer,rough:!!s.hz.rough},
    bodies:s.bodies.filter(b=>!b.isMoon).map(b=>({id:b.id,name:b.name,kind:b.kind,star:!!b.isStar,el:b.el||null,
      stellar:b.isStar?{spectral:b.spt??null,temperatureK:b.Teff??null,luminositySun:b.L??null,massSun:b.massSun??null,lifetimeGyr:b.spanGyr??null}:null,
      radiusKm:b.radiusKm,periodDays:b.periodDays??null,gravity:b.gravity??null,surfaceK:b.surfaceK??null,
      pressureAtm:b.atmosphere?.pressureAtm??null,moons:b.moons?.length??0,rings:!!b.rings})),
    moonOrbits:s.bodies.filter(b=>b.isMoon).map(b=>({id:b.id,parent:b.parent,name:b.name,radiusKm:b.radiusKm,aKm:b.moon.aKm,phase0:b.moon.phase0,incl:b.incl,periodDays:b.periodDays})), maps,
    belts:s.belts.map(b=>({a:b.a,halfWidth:b.halfWidth})), notes:s.notes.slice(0,20)};
}
if(typeof module==='object'&&module.exports)module.exports={convert};
else root.HoloSolarifyAdapter={convert};
})(typeof window!=='undefined'?window:this);
