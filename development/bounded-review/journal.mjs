import { CONTRACT, develop, hash, knownObjective } from './controller.mjs';

export function validId(id) {
  return typeof id === 'string' && /^[a-z0-9][a-z0-9-]{7,47}$/.test(id);
}
export class ProgrammingJournal {
  constructor(db) { this.db = db; }

  async read(id) {
    return this.db.prepare('SELECT * FROM dev_programming_runs_v1 WHERE request_id = ?').bind(id).first();
  }

  async recall(id) {
    if (!validId(id)) throw new Error('REQUEST_INVALID');
    const row = await this.read(id);
    if (!row) throw new Error('RUN_NOT_FOUND');
    if (row.contract !== CONTRACT || !knownObjective(row.objective)) throw new Error('EVIDENCE_CORRUPT');
    if (row.state === 'RUNNING') return { state: row.state, objective: row.objective };
    const expected = await develop(row.objective);
    const evidence = JSON.stringify(expected);
    if (row.evidence_json !== evidence || row.evidence_sha256 !== await hash(evidence)
        || row.state !== expected.status) throw new Error('EVIDENCE_CORRUPT');
    return { state: row.state, evidence: expected };
  }

  async build(id, objective) {
    if (!validId(id) || !knownObjective(objective)) throw new Error('REQUEST_INVALID');
    await this.db.prepare(
      "INSERT INTO dev_programming_runs_v1(request_id, objective, contract, state) VALUES (?, ?, ?, 'RUNNING') "
      + 'ON CONFLICT(request_id) DO NOTHING'
    ).bind(id, objective, CONTRACT).run();
    const row = await this.read(id);
    if (row?.objective !== objective || row.contract !== CONTRACT) throw new Error('REQUEST_CONFLICT');
    if (row.state === 'RUNNING') {
      const result = await develop(objective);
      const evidence = JSON.stringify(result);
      await this.db.prepare(
        'UPDATE dev_programming_runs_v1 SET state = ?, evidence_json = ?, evidence_sha256 = ? '
        + "WHERE request_id = ? AND state = 'RUNNING' AND objective = ? AND contract = ?"
      ).bind(result.status, evidence, await hash(evidence), id, objective, CONTRACT).run();
    }
    const stored = await this.recall(id);
    if (stored.state === 'RUNNING') throw new Error('WRITE_UNCONFIRMED');
    return stored;
  }
}
