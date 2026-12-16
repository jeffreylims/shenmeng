using System;
using Microsoft.Xna.Framework;

namespace 深梦物语;

public static class Program
{
    [STAThread]
    static void Main(string[] args)
    {
        string shot = null;
        string scene = "village";
        int frames = 0;
        bool talk = false, caseFile = false;
        string at = null, walk = null;
        bool noNarr = false, doSave = false;
        string confront = null, ending = null, ability = null;
        int stable = -1, proPage = 0;
        string demoTl = null, demoCase7 = null;
        bool selftest = false, caseEmpty = false, brief = false, dreamMap = false, demoCycle = false, demoChoice = false, demoRecord = false, demoTouch = false, demoLook = false, demoPause = false;
        string demoOutcome = null, demoCut = null, give = null, ask = null, evs = null;
        bool quiz = false;
        int pick = -1;
        float clock = -1f;
        for (int i = 0; i < args.Length; i++)
        {
            if (args[i] == "--shot" && i + 1 < args.Length) shot = args[++i];
            else if (args[i] == "--frames" && i + 1 < args.Length) frames = int.Parse(args[++i]);
            else if (args[i] == "--scene" && i + 1 < args.Length) scene = args[++i];
            else if (args[i] == "--talk") talk = true;
            else if (args[i] == "--case") caseFile = true;
            else if (args[i] == "--at" && i + 1 < args.Length) at = args[++i];
            else if (args[i] == "--walk" && i + 1 < args.Length) walk = args[++i];
            else if (args[i] == "--nonarr") noNarr = true;
            else if (args[i] == "--save") doSave = true;
            else if (args[i] == "--confront" && i + 1 < args.Length) confront = args[++i];
            else if (args[i] == "--ending" && i + 1 < args.Length) ending = args[++i];
            else if (args[i] == "--ability" && i + 1 < args.Length) ability = args[++i];
            else if (args[i] == "--stable" && i + 1 < args.Length) stable = int.Parse(args[++i]);
            else if (args[i] == "--selftest") selftest = true;
            else if (args[i] == "--caseempty") caseEmpty = true;
            else if (args[i] == "--brief") brief = true;
            else if (args[i] == "--map") dreamMap = true;
            else if (args[i] == "--cycle") demoCycle = true;
            else if (args[i] == "--choice") demoChoice = true;
            else if (args[i] == "--outcome" && i + 1 < args.Length) demoOutcome = args[++i];
            else if (args[i] == "--cut" && i + 1 < args.Length) demoCut = args[++i];
            else if (args[i] == "--record") demoRecord = true;
            else if (args[i] == "--touch") demoTouch = true;
            else if (args[i] == "--look") demoLook = true;
            else if (args[i] == "--pause") demoPause = true;
            else if (args[i] == "--pro") proPage = int.Parse(args[++i]);
            else if (args[i] == "--nofocus") Game1.NoFocus = true;
            else if (args[i] == "--give" && i + 1 < args.Length) give = args[++i];
            else if (args[i] == "--ask" && i + 1 < args.Length) ask = args[++i];
            else if (args[i] == "--clock" && i + 1 < args.Length) clock = float.Parse(args[++i]);
            else if (args[i] == "--ev" && i + 1 < args.Length) evs = args[++i];
            else if (args[i] == "--tl" && i + 1 < args.Length) demoTl = args[++i];
            else if (args[i] == "--case7") demoCase7 = "1";
            else if (args[i] == "--quiz") quiz = true;
            else if (args[i] == "--quizsel" && i + 1 < args.Length) pick = int.Parse(args[++i]);
        }
        if (selftest)
        {
            using var g = new Game1(null, 0, "room_office", false, false, null, null, true, false, null, null, null, -1, true, false);
            g.Run();
            return;
        }
        using var game = new Game1(shot, frames, scene, talk, caseFile, at, walk, noNarr, doSave, confront, ending, ability, stable, false, caseEmpty, brief, dreamMap, demoCycle, demoChoice, demoOutcome, demoCut, demoRecord, demoTouch, demoLook, demoPause, proPage, give, ask, clock, evs, quiz, pick, demoTl, demoCase7 != null);
        game.Run();
    }
}
