<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `add_connector` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->

## Project rules

- Backend is the user's own Supabase project plus a FastAPI service, not Lovable Cloud: browser config comes only from `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_API_URL` (typed in `src/env.d.ts`). Why: the user specified this architecture.
- The frontend never INSERTs or UPDATEs `public.pagos`; orders are created only via `POST ${VITE_API_URL}/api/pulsos` (`src/lib/pulso-api.ts`), and Supabase is used for SELECT + Realtime on settled rows only. Why: payment confirmation must happen in the backend.
- Pulse rules (tiers, amount/message validation, tracking key) live in `src/lib/pulso.ts` with tests in `src/test/pulso.test.ts`. Why: one tested source for payment rules.
- All UI copy is in Spanish. Why: user requirement.
- Public browser config (`VITE_*`) lives in the committed root `.env`; only publishable values go there. Why: the project has no Lovable Cloud to inject them.
