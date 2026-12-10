"use strict";

// Scores and manually checked steps are independent. Bookmark IDs survive reordering.
const scores = (() => {
  const prefix = "practice.quiz.v1.";
  const memory = new Map();
  function get(id) {
    try {
      const row = memory.get(id) || JSON.parse(localStorage.getItem(prefix + id) || "null");
      if (row && Number.isInteger(row.attempts) && row.attempts > 0 &&
          [row.last,row.best].every(v => Number.isInteger(v) && v >= 0 && v <= 3) &&
          row.best >= row.last) return row;
    } catch { /* Storage may be disabled or contain a broken entry. */ }
    return {last:0, best:0, attempts:0};
  }
  function record(id, value) {
    const old = get(id);
    const row = {last:value, best:Math.max(old.best, value), attempts:old.attempts+1};
    try {
      localStorage.setItem(prefix + id, JSON.stringify(row));
      memory.delete(id);
    } catch {
      memory.set(id, row);
    }
    return {...row, temporary:memory.has(id)};
  }
  return {get, record, prefix};
})();
