import fs from 'fs';
import path from 'path';
import { createBackendModule } from '@backstage/backend-plugin-api';
import { scaffolderActionsExtensionPoint } from '@backstage/plugin-scaffolder-node/alpha';
import { createTemplateAction } from '@backstage/plugin-scaffolder-node';

export const omActionsModule = createBackendModule({
  pluginId: 'scaffolder',
  moduleId: 'omActions',
  register(env) {
    env.registerInit({
      deps: { scaffolder: scaffolderActionsExtensionPoint },
      async init({ scaffolder }) {
        scaffolder.addActions(
          createTemplateAction({
            id: 'my:custom:action',
            description: 'Creates a new file in the temp workspace',
            async handler(ctx) {
              const filePath = path.join(ctx.workspacePath, 'created-by-action.txt');
              fs.writeFileSync(filePath, 'Created by my:custom:action', 'utf8');
              ctx.logger.info(`Created file: ${filePath}`);
            },
          }),
        );
      },
    });
  },
});
