const getPDF = require('./pdfGen')

exports.handler = async (event, _, callback) => {
  const url = event.queryStringParameters && event.queryStringParameters.p ? event.queryStringParameters.p : ''
  const headers = {
    'Content-Disposition': 'attachment;filename=ndla.pdf',
    'Content-type': 'application/pdf',
    'Access-Control-Allow-Origin': '*'
  }
  let result = false
  let error = null
  try {
    result = await getPDF(url)
  } catch (e) {
    error = e
  }
  callback(null, {
    'isBase64Encoded': !!result, // Set to `true` for binary support.
    'statusCode': result ? 200 : 500,
    headers: result ? headers : {},
    body: result ? result.toString('base64') : JSON.stringify({ error })
  })
}
