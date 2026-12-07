# RBZ v0.4 accounting reproduction

R10 remains open. Targeted Python execution of the supplied size algorithm, not the complete class, confirmed insertion 78 bytes, removal 152 bytes, residual -74 bytes. Expected residual zero.

```python
def size(d):
    return sum(len(k.encode())+(len(v.encode()) if isinstance(v,str) else len(str(v).encode()) if v is not None else 0) for k,v in d.items())
p=dict(subject='A',predicate='status',value='open',source='S',source_origin_id='O',context='today',confidence=None)
r=dict(p,claim_id='12345678-1234-1234-1234-123456789012',timestamp=100.0,expires_at=3700.0)
print(size(p),size(r),size(p)-size(r))
assert size(p)-size(r)<0
```

Observed: 78 152 -74. Insertion and deletion must use identical accounting scope or a stored immutable charge. Regression must cover expiry, multiple records, clear, rejected insertions and concurrent operations. All R01–R12 remain open pending complete reproducible verification. No production changes. Prior reported full-suite results lack reproducible artifacts and are not acceptance evidence.
