const path = require("path");

const ROOT_DIR = __dirname;
const SOURCE_DIR = path.join(ROOT_DIR, "SourceCode");
module.exports = {
    apps: [
        {
            name: "MagicMirror",
            script: "npm",
            args: "start",
            cwd: path.join(SOURCE_DIR, "MagicMirror"),
            interpreter: "none",
            autorestart: true,
            restart_delay: 5000,
            time: true
        },
        {
            name: "VoiceService",
            script: "/usr/bin/python",
            args: path.join(SOURCE_DIR, "Services", "start.py"),
            cwd: SOURCE_DIR,
            interpreter: "none",
	    env: {
		PYTHONPATH: SOURCE_DIR
	    },
            autorestart: true,
            restart_delay: 5000,
            time: true
        },
	{
            name: "DisplayPresence",
            script: "/usr/bin/python3",
            args: path.join(SOURCE_DIR, "Services", "display_presence_service.py"),
            cwd: SOURCE_DIR,
            interpreter: "none",
            autorestart: true,
            restart_delay: 5000,
            time: true
        }
    ]
};
