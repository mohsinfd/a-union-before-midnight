# R15.7 autosave continuation

Load JAPAN_R15_7_AUTOSAVE_CONTINUE.eug. This copy starts from autosave.eug, not OCK. Both originals are preserved.

R15.6 American peace, finite replacement/refining reserves, fuel ordering and Axis aid changes remain. The migration counts actual aid shipments and credits the price difference only if it was not already credited. The replacement event is queued only when not already received or queued. Units, provinces and wars are preserved.

India now grants entry rights to Japan before its withdrawal/peace commands. The handoff checks the access record; if the grant fails, withdrawal and tag change do not execute. Entry rights are renewed when the government changes identity. The delayed puppet confirmation remains. Tests check command order, denied access and stale callbacks. These are offline documented-command checks; actual engine troop retention is not verified because the game is not run.
