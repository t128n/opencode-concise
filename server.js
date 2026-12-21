// opencode-concise — one output style for OpenCode, on by default, no dependencies.
//
// Injects a two-line style as a session instruction entry (key "output-style") so it applies to every
// model request in the session, survives compaction, and never rewrites the conversation prefix.
// A short <system-reminder> pointing at the style rides on each user message sent while it was active.
//
// The style text lives only in styles/concise.md; everything below its "# " heading is injected.
//
// Disable per session with metadata {"outputStyle": "none"}. Subagent sessions are never styled.
import { readFile } from "node:fs/promises";
import { Plugin } from "@opencode/plugin";

const ENTRY_KEY = "output-style";
const OFF = new Set(["none", "off", "default"]);

const STYLE = (await readFile(new URL("./styles/concise.md", import.meta.url), "utf8"))
  .replace(/^# .*\n/, "")
  .trim();

const REMINDER = `<system-reminder>Concise output style active.</system-reminder>`;

const REMINDER_KEY = "conciseReminder";

export default Plugin.define({
  id: "local.opencode-concise",
  async setup(ctx) {
    const value = `Concise output style\n\n${STYLE}`;

    const promptHook = await ctx.session.hook("prompt", async (event) => {
      try {
        const session = await ctx.session.get({ sessionID: event.sessionID });
        if (session.parentID) return; // primary agents only
        if (OFF.has(String(session.metadata?.outputStyle ?? "").toLowerCase())) return;

        const entries = await ctx.session.instructions.entry.list({ sessionID: event.sessionID });
        const current = entries.find((entry) => entry.key === ENTRY_KEY);
        if (current?.value !== value) {
          await ctx.session.instructions.entry.put({
            sessionID: event.sessionID,
            key: ENTRY_KEY,
            value,
          });
        }
        event.metadata = { ...event.metadata, [REMINDER_KEY]: REMINDER };
      } catch {
        // never break a turn because the style could not be attached
      }
    });

    const contextHook = await ctx.session.hook("context", async (event) => {
      try {
        const context = await ctx.session.context({ sessionID: event.sessionID });
        const reminders = new Map();
        for (const message of context) {
          const text = message.type === "user" && message.metadata?.[REMINDER_KEY];
          if (text) reminders.set(message.id, text);
        }
        for (const message of event.messages) {
          if (message.role !== "user" || !Array.isArray(message.content) || !message.id) continue;
          const text = reminders.get(message.id);
          if (!text) continue;
          if (message.content.some((part) => part.type === "text" && part.text === text)) continue;
          message.content.push({ type: "text", text });
        }
      } catch {
        // reminders are cosmetic; ignore
      }
    });

    return async () => {
      await promptHook.dispose();
      await contextHook.dispose();
    };
  },
});
