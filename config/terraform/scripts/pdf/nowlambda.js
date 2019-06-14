/* eslint node/no-deprecated-api: 0 */

const { parse } = require('url')
const getPDF = require('./pdfGen')

// This is for now server
module.exports = async (req, res) => {
  let result = ''
  const { path = '' } = parse(req.url, true)
  try {
    result = await getPDF(path)
    res.setHeader('Content-Disposition', 'attachment;filename=ndla.pdf')
    res.setHeader('Content-type', 'application/pdf')
    res.setHeader('Access-Control-Allow-Origin', '*')
    res.statusCode = 200
    res.end(result)
  } catch (error) {
    res.end({
      error
    })
  }
}
