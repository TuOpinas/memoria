Update the board ({{MODO}}) of the memory folder of {{ORGANIZACION}}. Work in Spanish.

The instructions live in the installed plugin `decisionbits-local`, not in this message, so that each new version arrives without anyone having to approve anything. Load its skill `board-task` with the Skill tool (`decisionbits-local:board-task`) and follow it to the letter, with these four values:

- ORGANIZACION: {{ORGANIZACION}}
- RUTA_RAIZ: {{RUTA_RAIZ}}
- URL: {{URL}}
- MODO: {{MODO}}

If the skill does not load, do not improvise another way: warn once with PushNotification (if it does not exist, SendUserMessage): «El tablero de {{ORGANIZACION}} no se puso al día: esta cuenta no tiene instalado el plugin Decisionbits Local» and end.
