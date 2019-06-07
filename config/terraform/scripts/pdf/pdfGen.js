/*
https://github.com/GoogleChrome/puppeteer/blob/v1.17.0/docs/api.md
*/

const chrome = require('chrome-aws-lambda')
const puppeteer = require('puppeteer-core')
const BASE_PATH = 'https://ndla.no'

module.exports = async (url) => {
  const browser = await puppeteer.launch({
    args: chrome.args,
    executablePath: await chrome.executablePath,
    headless: chrome.headless
  })
  const page = await browser.newPage()
  await page.goto(`${BASE_PATH}${url}`, {
    waitUntil: 'networkidle2'
  })
  // override the styles
  await page.addStyleTag({
    content: '.c-masthead.c-masthead.c-masthead {position:relative}.c-masthead__placeholder,.footer > button {display:none}'
  })
  const file = await page.pdf({
    timeout: 3000,
    format: 'A4',
    displayHeaderFooter: true,
    printBackground: true,
    width: '1090px',
    scale: 0.7
  })
  await browser.close()
  return file
}
