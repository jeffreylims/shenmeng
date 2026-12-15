using System;
using System.Collections.Generic;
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
        if (_map.IsRoom) return;

        for (int i = 0; i < _npcs.Count; i++)
        {
            var (id, pos) = _npcs[i];
            if (!PatrolEnd.TryGetValue(id, out var end)) { _npcMove[id] = false; continue; }

            var home = _npcHome[id];
            var far = new Vector2(end.x * T + 16, end.y * T + 30);
            var target = _npcGo[id] ? far : home;

            float wait = _npcWait[id];
            if (wait > 0f) { _npcWait[id] = wait - dt; _npcMove[id] = false; continue; }

            var d = target - pos;
            float dist = d.Length();
            if (dist <= 3f)
            {
                _npcs[i] = (id, target);
                _npcGo[id] = !_npcGo[id];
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
