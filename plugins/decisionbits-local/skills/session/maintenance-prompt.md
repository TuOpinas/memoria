Maintenance ({{CADENCIA}}) of the memory folder of {{ORGANIZACION}}. Work in Spanish.

Before anything, without loading anything: if the cadence is mensual and today, in {{ZONA}}, is after the 7th of the month, end without doing anything and without notifying (the monthly one runs on the first Friday of the month).

The instructions live in the installed plugin `decisionbits-local`, not in this message. Load the skill `decisionbits-local:session` with the Skill tool and follow its annex `maintenance.md`, the part «When the task runs», with these values:

- CARPETA: {{CARPETA}} (in the console, `$HOME/mnt/{{CARPETA}}`)
- CUENTA: {{CUENTA}}
- ZONA: {{ZONA}}
- DIAS: {{DIAS}}
- CADENCIA: {{CADENCIA}}

Write nothing in the folder and move nothing to `_ARCHIVO`: leave the summary, the list (also that of IN_VIEW) and the question, and fix or move only if the person answers in this conversation.

If the skill does not load, do not improvise another way: notify once with PushNotification (if it does not exist, SendUserMessage), «El mantenimiento de {{ORGANIZACION}} no corrió: esta cuenta no tiene instalado el plugin Decisionbits Local», and end.
