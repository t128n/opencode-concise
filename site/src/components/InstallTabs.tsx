import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import CopyCommand from "./CopyCommand"

const REPO = "https://github.com/t128n/opencode-concise"

const TABS = [
  {
    id: "global",
    label: "Global",
    cmd: `git clone ${REPO} ~/.config/opencode/plugins/opencode-concise`,
    note: "Applies to every project. OpenCode loads each directory under ~/.config/opencode/plugins/.",
  },
  {
    id: "project",
    label: "Project",
    cmd: `git clone ${REPO} .opencode/plugins/opencode-concise`,
    note: "Run from the repository root. OpenCode discovers <repo>/.opencode/plugins/ the same way.",
  },
  {
    id: "update",
    label: "Update",
    cmd: "git -C ~/.config/opencode/plugins/opencode-concise pull",
    note: "New sessions load the update without a restart.",
  },
  {
    id: "off",
    label: "Turn off",
    cmd: `opencode api session.create -d '{"location":{"directory":"'$PWD'"},"metadata":{"outputStyle":"none"}}'`,
    note: "Set the session metadata outputStyle to none, off or default before the first prompt.",
  },
]

export default function InstallTabs() {
  return (
    <Tabs defaultValue="global" className="gap-4">
      <TabsList variant="line" className="max-w-full justify-start overflow-x-auto font-mono [scrollbar-width:none]">
        {TABS.map((t) => (
          <TabsTrigger key={t.id} value={t.id} className="px-2.5 text-xs">
            {t.label}
          </TabsTrigger>
        ))}
      </TabsList>
      {TABS.map((t) => (
        <TabsContent key={t.id} value={t.id} className="space-y-3">
          <CopyCommand cmd={t.cmd} />
          <p className="font-mono text-xs text-muted-foreground">{t.note}</p>
        </TabsContent>
      ))}
    </Tabs>
  )
}
