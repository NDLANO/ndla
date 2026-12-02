/*oxlint-disable*/
interface Window {
  MathJax: any;
  _mtm: any;
}
/*oxlint-enable*/

interface ImportMetaEnv {
  // Defined by ndlaMathJaxPlugin in vite.config.base.mts
  readonly MATHJAX_SRC: string;
  readonly MATHJAX_PATHS: { mathjax: string; fonts: string };
}
