/**
 * Site settings — edit before going live.
 *
 * formEndpoint  URL that receives enquiry form posts (e.g. a Formspree form URL
 *               "https://formspree.io/f/xxxxxxx", or your own API). Submissions are
 *               sent as multipart/form-data with an `Accept: application/json` header.
 *               Leave empty on Netlify to use Netlify Forms (posts to "/").
 * contactEmail  Shown to visitors if a submission fails, so no enquiry is lost.
 */
window.GENOVA_CONFIG = {
  formEndpoint: '',
  contactEmail: ''
};
