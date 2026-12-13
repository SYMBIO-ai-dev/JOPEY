// Local programming lab. No storage, network or access decisions.
export function objectiveFor(request) {
  if (typeof request !== 'string' || request.length > 80) return null;
  const match = /^(count|select) values (above|below) ([0-9])$/i.exec(request);
  return match && match.slice(1).join('-').toLowerCase();
}

export function thresholdSpecs() {
  const specs = Object.create(null);
  const samples = [[], [-10000,10000], [1,1,2,3,5], Array(16).fill(4),
    ...Array.from({length:12},(_,i)=>[i-1])];
  for (const action of ['count','select']) {
    for (const direction of ['above','below']) {
      for (let limit=0;limit<=9;limit++) {
        const cases = samples.map(input=>{
          const subset = input.filter(x=>direction==='above'?x>limit:x<limit);
          return [input,action==='count'?subset.length:subset];
        });
        specs[[action,direction,limit].join('-')] = {
          version:1, type:'threshold-'+action, cases
        };
      }
    }
  }
  return specs;
}

// Enumerate from the result type alone. The solver never sees a requested threshold.
export function* enumerate(type) {
  if (!['threshold-count','threshold-select'].includes(type)) throw Error('INVALID_TYPE');
  for (let n=0;n<=9;n++) {
    const literal=['literal',n], item=['item'];
    for (const pair of [[literal,item],[item,literal]]) {
      const filter=['filter',['input'],['less',...pair]];
      yield type==='threshold-count'?['length',filter]:filter;
    }
  }
}
