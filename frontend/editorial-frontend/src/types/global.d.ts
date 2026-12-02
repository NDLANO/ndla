/*
 * Copyright (c) 2019-present, NDLA.
 * This source code is licensed under the GPLv3 license found in the
 * LICENSE file in the root directory of this source tree.
 */

/*eslint-disable*/
interface Window {
  MathJax: any;
  h5pResizerInitialized?: boolean;
}
/*eslint-enable*/

interface ImportMetaEnv {
  // Defined by ndlaMathJaxPlugin in vite.config.base.mts
  readonly MATHJAX_SRC: string;
  readonly MATHJAX_PATHS: { mathjax: string; fonts: string };
}
