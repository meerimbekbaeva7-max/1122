import {Config} from '@remotion/cli/config';
// In the cloud container use the preinstalled Chromium headless shell; on a normal computer Remotion downloads its own.
const shell = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
import fs from 'fs';
if (process.env.REMOTION_CHROME || fs.existsSync(shell)) Config.setBrowserExecutable(process.env.REMOTION_CHROME || shell);
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setCodec('h264');
Config.setCrf(18);
Config.setPixelFormat('yuv420p');
