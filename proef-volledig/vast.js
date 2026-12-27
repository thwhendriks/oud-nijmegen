// WGSL kent getallen die pas bij het bouwen van een programma vastliggen (override). De Safari van een iPhone struikelt daarover: "Failed to evaluate
// override value", en dan ging het hele weer niet aan (#264). De bibliotheek voor de dampkring staat er vol mee. Hier worden het gewone vaste getallen.

const SOM = /^[\w\s.+\-*/()]+$/;
/** Dezelfde code, met elke override als const. waarden: de constants van het programma; wat daar niet in staat krijgt zijn eigen standaardwaarde. */
export function zonderOverride(code, waarden = {}) {
  const vast = {};
  return code.replace(/\boverride\s+(\w+)\s*(?::\s*(\w+)\s*)?=\s*([^;]+);/g, (_, naam, soort = 'f32', som) => {
    let v = waarden[naam];
    if (v === undefined) {
      if (!SOM.test(som)) throw new Error(`${naam}: onbekende som`);
      v = new Function('exp', ...Object.keys(vast), `return ${som};`)(Math.exp, ...Object.values(vast));        // tekst uit onze eigen bibliotheek
    }
    v = vast[naam] = soort === 'f32' ? Math.fround(Number(v)) : Number(v);
    if (!Number.isFinite(v)) throw new Error(`${naam} is geen getal`);
    return `const ${naam}: ${soort} = ${soort === 'bool' ? Boolean(v) : soort === 'f32' && Number.isInteger(v) ? v.toFixed(1) : v};`;
  });
}
/** Een videokaart die bij het bouwen van een rekenprogramma zelf de vaste getallen invult. Al het andere gaat gewoon door. */
export function zonderOverrides(device) {
  const bouw = (naam) => ({ compute: { module, constants, ...rest }, ...q }) => device[naam]({ ...q, compute: { ...rest, module: device.createShaderModule({ ...module, code: zonderOverride(module.code, constants) }) } });
  const eigen = { createShaderModule: (q) => q, createComputePipeline: bouw('createComputePipeline'), createComputePipelineAsync: bouw('createComputePipelineAsync') };
  return new Proxy(device, { get(d, k) { if (k in eigen) return eigen[k]; const v = d[k]; return typeof v === 'function' ? v.bind(d) : v; } });
}
