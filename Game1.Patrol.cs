using System;
using System.Collections.Generic;
using System.Linq;
using Microsoft.Xna.Framework;

namespace 深梦物语;

/// <summary>
/// 村口的人不再钉在原地：每人一条两站路线（门口 ↔ 街上另一头），走到就停一会儿，
/// 停够了再回去。室内的人不动。玩家靠近时他会转身看你，走的时候脸朝行进方向。
/// </summary>
public partial class Game1
{
    // 两站路线：第一站就是 home，第二站用这个表
    static readonly Dictionary<string, (int x, int y)> PatrolEnd = new()
    {
        ["holman"] = (43, 28),
        ["cole"] = (32, 22),
        ["betty"] = (52, 22),
        ["kayla"] = (56, 22),
        ["tom"] = (23, 53),
        ["ned"] = (13, 47)
    };

    readonly Dictionary<string, bool> _npcGo = new();      // false=回家，true=去远端
    readonly Dictionary<string, float> _npcWait = new();   // 到了站着歇多久
    readonly Dictionary<string, bool> _npcMove = new();
    readonly Dictionary<string, Vector2> _npcDir = new();
    bool _patrolReady;

    void InitPatrol()
    {
        _npcGo.Clear(); _npcWait.Clear(); _npcMove.Clear(); _npcDir.Clear();
        foreach (var id in PatrolEnd.Keys)
        {
            _npcGo[id] = (id.GetHashCode() & 1) == 1;      // 各自错开，别一起出发
            _npcWait[id] = 1.2f + (id.Length % 4) * 0.9f;
            _npcMove[id] = false;
        }
        _patrolReady = true;
    }

    void UpdateNpcPatrol(float dt)
    {
        if (!_patrolReady) InitPatrol();
        // v30：室内的人也按日程换位；这里只算村口和室内，礁石滩照旧

        for (int i = 0; i < _npcs.Count; i++)
        {
            var (id, pos) = _npcs[i];

            // 有日程的：按当前时点走到那一站，到点自己走，不瞬移
            var def = Data.Npcs.FirstOrDefault(q => q.id == id);
            Vector2 target;
            if (def?.sched != null && def.sched.Count > 0)
            {
                var st = def.sched[Math.Clamp(SchedIndex, 0, def.sched.Count - 1)];
                target = new Vector2(st.pos[0] * T + 16, st.pos[1] * T + 30);
            }
            else if (PatrolEnd.TryGetValue(id, out var end))
            {
                target = _npcGo[id] ? new Vector2(end.x * T + 16, end.y * T + 30) : _npcHome[id];
            }
            else { _npcMove[id] = false; continue; }

            float wait = _npcWait.TryGetValue(id, out var wt) ? wt : 0f;   // 只有日程、不在两站表里的人也要能走
            if (wait > 0f) { _npcWait[id] = wait - dt; _npcMove[id] = false; continue; }

            var d = target - pos;
            float dist = d.Length();
            if (dist <= 3f)
            {
                _npcs[i] = (id, target);
                _npcGo[id] = !_npcGo[id];
                if (def?.sched != null) { _npcMove[id] = false; continue; }
                _npcWait[id] = 2.6f + (id.Length % 3) * 1.4f;   // 到了停 2.6~5.4 秒
                _npcMove[id] = false;
                Sfx.Play("step", 0.25f);
                continue;
            }

            var dir = d / dist;
            float step = 26f * dt;
            _npcDist[id] = (_npcDist.TryGetValue(id, out var dd) ? dd : 0f) + MathF.Min(step, dist);
            _npcs[i] = (id, pos + dir * MathF.Min(step, dist));
            _npcMove[id] = true;
            _npcDir[id] = dir;
        }
    }
}
