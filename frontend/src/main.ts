import { hideBrowserMenu } from './ui/browser-menu';
import { bootScale } from './ui/ui-scale';
import { migrateStorage } from './ui/storage-migrate';
import { startApp } from './app';
import { startLanguage, startPageTranslator } from './ui/i18n';
import { loadWindowKey } from './engine/window-key';

if (!document.documentElement.hasAttribute('data-demo-id')) hideBrowserMenu();
bootScale();
migrateStorage();
void loadWindowKey().then(() => startLanguage()).finally(() => {
  startApp();
  startPageTranslator();
});
