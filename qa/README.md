# BPP23 Automated QA — Build 01.6D
Run from qa directory with Node.js 20+:

    npm install
    npx playwright install chromium
    npm test
    npm run report

15 scenarios x 3 viewport projects = 45 planned executions. Local server binds 127.0.0.1 only; isolated browser contexts and synthetic image/text. No production deployment. Mobile emulation is not a physical device test. Reports and screenshots stay local. This suite has not yet been executed against the repository.