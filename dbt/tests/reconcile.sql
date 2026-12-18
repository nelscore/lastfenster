select 1 as mismatch from {{ ref('monthly') }}
having count(*)<>12 or sum(batches)<>251 or abs(sum(gain)-66537.405)>0.001 or min(incremental)<-0.001
