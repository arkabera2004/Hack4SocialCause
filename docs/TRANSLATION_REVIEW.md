# Translation review checklist

Hindi and Nepali text in TeestaGuard was written by the team, not reviewed by a
native speaker — see [`docs/validation/resident-survey.md`](validation/resident-survey.md)
("Nepali text: native-speaker review pending") and the note at the top of
`frontend/src/i18n/strings.ts`. Every Hindi/Nepali string in the app is listed
below, generated directly from the source files, so a reviewer can go line by line.

One row per language per string. "English" is the source text the translation is
meant to match; "Current text" is exactly what ships today.

| File | Key | English | Current text | Reviewer's correction | Reviewed by |
|---|---|---|---|---|---|
| `backend/app/i18n/reasons.json` | `rain_heavy` (hi) | Heavy rain forecast: {rain_72h} mm in the next 72 hours | भारी बारिश का पूर्वानुमान: अगले 72 घंटों में {rain_72h} मिमी | | |
| `backend/app/i18n/reasons.json` | `rain_heavy` (ne) | Heavy rain forecast: {rain_72h} mm in the next 72 hours | भारी वर्षाको पूर्वानुमान: अर्को 72 घण्टामा {rain_72h} मि.मी. | | |
| `backend/app/i18n/reasons.json` | `river_high` (hi) | River at {gauge} is {level} m (danger level {danger} m) | {gauge} पर नदी का स्तर {level} मीटर है (खतरे का स्तर {danger} मीटर) | | |
| `backend/app/i18n/reasons.json` | `river_high` (ne) | River at {gauge} is {level} m (danger level {danger} m) | {gauge} मा नदीको सतह {level} मिटर छ (खतराको सतह {danger} मिटर) | | |
| `backend/app/i18n/reasons.json` | `surge_upstream` (hi) | Flood surge detected upstream at {gauge} | {gauge} पर ऊपर की ओर बाढ़ की लहर दर्ज | | |
| `backend/app/i18n/reasons.json` | `surge_upstream` (ne) | Flood surge detected upstream at {gauge} | माथि {gauge} मा बाढीको छाल देखियो | | |
| `backend/app/i18n/reasons.json` | `glof_exposure` (hi) | {km} km downstream of {lake}, a high-risk glacial lake | {lake} (उच्च जोखिम वाली हिमनद झील) से {km} किमी नीचे | | |
| `backend/app/i18n/reasons.json` | `glof_exposure` (ne) | {km} km downstream of {lake}, a high-risk glacial lake | {lake} (उच्च जोखिमयुक्त हिमताल) बाट {km} कि.मी. तल | | |
| `backend/app/i18n/reasons.json` | `landslide_slope` (hi) | Steep slopes with a known landslide zone nearby | खड़ी ढलान और पास में भूस्खलन-संभावित क्षेत्र | | |
| `backend/app/i18n/reasons.json` | `landslide_slope` (ne) | Steep slopes with a known landslide zone nearby | भिरालो जमिन र नजिकै पहिरो जाने क्षेत्र | | |
| `backend/app/i18n/reasons.json` | `low_all` (hi) | No major hazard signals right now | अभी कोई बड़ा खतरा संकेत नहीं | | |
| `backend/app/i18n/reasons.json` | `low_all` (ne) | No major hazard signals right now | अहिले कुनै ठूलो खतराको संकेत छैन | | |
| `backend/app/i18n/alerts.json` | `message` (hi) | TeestaGuard ALERT ({level}) for {village}: {hazard} risk is {level}. Move to higher ground now. Nearest shelter: {shelter} ({distance_km} km). Emergency: 112. | TeestaGuard चेतावनी ({level}) – {village}: {hazard} का खतरा {level} है। तुरंत ऊँचे स्थान पर जाएँ। निकटतम आश्रय: {shelter} ({distance_km} किमी)। आपातकालीन नंबर: 112। | | |
| `backend/app/i18n/alerts.json` | `message` (ne) | TeestaGuard ALERT ({level}) for {village}: {hazard} risk is {level}. Move to higher ground now. Nearest shelter: {shelter} ({distance_km} km). Emergency: 112. | TeestaGuard चेतावनी ({level}) – {village}: {hazard} को जोखिम {level} छ। तुरुन्तै अग्लो ठाउँमा जानुहोस्। नजिकको आश्रयस्थल: {shelter} ({distance_km} कि.मी.)। आपतकालीन नम्बर: 112। | | |
| `frontend/src/i18n/strings.ts` | `title` (hi) | 'TeestaGuard' | 'TeestaGuard' | | |
| `frontend/src/i18n/strings.ts` | `title` (ne) | 'TeestaGuard' | 'TeestaGuard' | | |
| `frontend/src/i18n/strings.ts` | `langLabel` (hi) | 'Language' | 'भाषा' | | |
| `frontend/src/i18n/strings.ts` | `langLabel` (ne) | 'Language' | 'भाषा' | | |
| `frontend/src/i18n/strings.ts` | `alertBannerHeading` (hi) | 'Active alert' | 'सक्रिय चेतावनी' | | |
| `frontend/src/i18n/strings.ts` | `alertBannerHeading` (ne) | 'Active alert' | 'सक्रिय चेतावनी' | | |
| `frontend/src/i18n/strings.ts` | `usingLocation` (hi) | 'Using your location' | 'आपका स्थान उपयोग हो रहा है' | | |
| `frontend/src/i18n/strings.ts` | `usingLocation` (ne) | 'Using your location' | 'तपाईंको स्थान प्रयोग गरिँदैछ' | | |
| `frontend/src/i18n/strings.ts` | `showingVillage` (hi) | (name) => `Showing: ${name}` | (name) => `दिखा रहे हैं: ${name}` | | |
| `frontend/src/i18n/strings.ts` | `showingVillage` (ne) | (name) => `Showing: ${name}` | (name) => `देखाइँदैछ: ${name}` | | |
| `frontend/src/i18n/strings.ts` | `change` (hi) | 'Change' | 'बदलें' | | |
| `frontend/src/i18n/strings.ts` | `change` (ne) | 'Change' | 'बदल्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `chooseVillage` (hi) | 'Choose your village' | 'अपना गाँव चुनें' | | |
| `frontend/src/i18n/strings.ts` | `chooseVillage` (ne) | 'Choose your village' | 'आफ्नो गाउँ छान्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `yourRiskNow` (hi) | 'Your risk now' | 'अभी आपका जोखिम' | | |
| `frontend/src/i18n/strings.ts` | `yourRiskNow` (ne) | 'Your risk now' | 'अहिले तपाईंको जोखिम' | | |
| `frontend/src/i18n/strings.ts` | `why` (hi) | 'Why' | 'क्यों' | | |
| `frontend/src/i18n/strings.ts` | `why` (ne) | 'Why' | 'किन' | | |
| `frontend/src/i18n/strings.ts` | `imSafe` (hi) | "I'm safe" | 'मैं सुरक्षित हूँ' | | |
| `frontend/src/i18n/strings.ts` | `imSafe` (ne) | "I'm safe" | 'म सुरक्षित छु' | | |
| `frontend/src/i18n/strings.ts` | `needHelp` (hi) | 'I need help' | 'मुझे मदद चाहिए' | | |
| `frontend/src/i18n/strings.ts` | `needHelp` (ne) | 'I need help' | 'मलाई मद्दत चाहियो' | | |
| `frontend/src/i18n/strings.ts` | `confirmationSafe` (hi) | 'Sent. Disaster teams can see this.' | 'भेज दिया गया। आपदा टीमें इसे देख सकती हैं।' | | |
| `frontend/src/i18n/strings.ts` | `confirmationSafe` (ne) | 'Sent. Disaster teams can see this.' | 'पठाइयो। विपद् टोलीहरूले यो देख्न सक्छन्।' | | |
| `frontend/src/i18n/strings.ts` | `confirmationHelp` (hi) | 'Sent. Disaster teams can see this.' | 'भेज दिया गया। आपदा टीमें इसे देख सकती हैं।' | | |
| `frontend/src/i18n/strings.ts` | `confirmationHelp` (ne) | 'Sent. Disaster teams can see this.' | 'पठाइयो। विपद् टोलीहरूले यो देख्न सक्छन्।' | | |
| `frontend/src/i18n/strings.ts` | `done` (hi) | 'Done' | 'हो गया' | | |
| `frontend/src/i18n/strings.ts` | `done` (ne) | 'Done' | 'भयो' | | |
| `frontend/src/i18n/strings.ts` | `nearestShelters` (hi) | 'Nearest shelters' | 'नज़दीकी आश्रय' | | |
| `frontend/src/i18n/strings.ts` | `nearestShelters` (ne) | 'Nearest shelters' | 'नजिकका आश्रयस्थलहरू' | | |
| `frontend/src/i18n/strings.ts` | `directions` (hi) | 'Directions' | 'दिशा-निर्देश' | | |
| `frontend/src/i18n/strings.ts` | `directions` (ne) | 'Directions' | 'दिशा निर्देश' | | |
| `frontend/src/i18n/strings.ts` | `capacity` (hi) | 'capacity' | 'क्षमता' | | |
| `frontend/src/i18n/strings.ts` | `capacity` (ne) | 'capacity' | 'क्षमता' | | |
| `frontend/src/i18n/strings.ts` | `reportIncident` (hi) | 'Report an incident' | 'घटना की रिपोर्ट करें' | | |
| `frontend/src/i18n/strings.ts` | `reportIncident` (ne) | 'Report an incident' | 'घटना रिपोर्ट गर्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `kindFlooding` (hi) | 'Flooding' | 'बाढ़' | | |
| `frontend/src/i18n/strings.ts` | `kindFlooding` (ne) | 'Flooding' | 'बाढी' | | |
| `frontend/src/i18n/strings.ts` | `kindLandslide` (hi) | 'Landslide' | 'भूस्खलन' | | |
| `frontend/src/i18n/strings.ts` | `kindLandslide` (ne) | 'Landslide' | 'पहिरो' | | |
| `frontend/src/i18n/strings.ts` | `kindRoadBlocked` (hi) | 'Road blocked' | 'सड़क अवरुद्ध' | | |
| `frontend/src/i18n/strings.ts` | `kindRoadBlocked` (ne) | 'Road blocked' | 'सडक अवरुद्ध' | | |
| `frontend/src/i18n/strings.ts` | `kindOther` (hi) | 'Other' | 'अन्य' | | |
| `frontend/src/i18n/strings.ts` | `kindOther` (ne) | 'Other' | 'अन्य' | | |
| `frontend/src/i18n/strings.ts` | `description` (hi) | 'Description' | 'विवरण' | | |
| `frontend/src/i18n/strings.ts` | `description` (ne) | 'Description' | 'विवरण' | | |
| `frontend/src/i18n/strings.ts` | `addPhoto` (hi) | 'Add photo' | 'फ़ोटो जोड़ें' | | |
| `frontend/src/i18n/strings.ts` | `addPhoto` (ne) | 'Add photo' | 'फोटो थप्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `submit` (hi) | 'Submit' | 'जमा करें' | | |
| `frontend/src/i18n/strings.ts` | `submit` (ne) | 'Submit' | 'पेश गर्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `submitSuccess` (hi) | 'Report sent. Thank you.' | 'रिपोर्ट भेज दी गई। धन्यवाद।' | | |
| `frontend/src/i18n/strings.ts` | `submitSuccess` (ne) | 'Report sent. Thank you.' | 'रिपोर्ट पठाइयो। धन्यवाद।' | | |
| `frontend/src/i18n/strings.ts` | `submitError` (hi) | 'Could not send report. Please try again.' | 'रिपोर्ट नहीं भेजी जा सकी। फिर से कोशिश करें।' | | |
| `frontend/src/i18n/strings.ts` | `submitError` (ne) | 'Could not send report. Please try again.' | 'रिपोर्ट पठाउन सकिएन। फेरि प्रयास गर्नुहोस्।' | | |
| `frontend/src/i18n/strings.ts` | `photoTooLarge` (hi) | 'Photo is too large. Please use a file under 5 MB.' | 'फ़ोटो बहुत बड़ी है। कृपया 5 MB से छोटी फ़ाइल चुनें।' | | |
| `frontend/src/i18n/strings.ts` | `photoTooLarge` (ne) | 'Photo is too large. Please use a file under 5 MB.' | 'फोटो धेरै ठूलो छ। कृपया 5 MB भन्दा सानो फाइल प्रयोग गर्नुहोस्।' | | |
| `frontend/src/i18n/strings.ts` | `checkInError` (hi) | 'Could not send. Please try again.' | 'भेजा नहीं जा सका। फिर से कोशिश करें।' | | |
| `frontend/src/i18n/strings.ts` | `checkInError` (ne) | 'Could not send. Please try again.' | 'पठाउन सकिएन। फेरि प्रयास गर्नुहोस्।' | | |
| `frontend/src/i18n/strings.ts` | `loadError` (hi) | 'Could not load data.' | 'डेटा लोड नहीं हो सका।' | | |
| `frontend/src/i18n/strings.ts` | `loadError` (ne) | 'Could not load data.' | 'डेटा लोड हुन सकेन।' | | |
| `frontend/src/i18n/strings.ts` | `retry` (hi) | 'Retry' | 'फिर से कोशिश करें' | | |
| `frontend/src/i18n/strings.ts` | `retry` (ne) | 'Retry' | 'फेरि प्रयास गर्नुहोस्' | | |
| `frontend/src/i18n/strings.ts` | `emergency` (hi) | 'Emergency: 112' | 'आपातकालीन: 112' | | |
| `frontend/src/i18n/strings.ts` | `emergency` (ne) | 'Emergency: 112' | 'आपतकालीन: 112' | | |
| `frontend/src/i18n/strings.ts` | `prototypeNotice` (hi) | 'Prototype · sample data' | 'प्रोटोटाइप · नमूना डेटा' | | |
| `frontend/src/i18n/strings.ts` | `prototypeNotice` (ne) | 'Prototype · sample data' | 'प्रोटोटाइप · नमूना डेटा' | | |
| `frontend/src/i18n/strings.ts` | `offlineBanner` (hi) | (time) => `Offline — showing information saved at ${time}` | (time) => `ऑफ़लाइन — ${time} को सहेजी गई जानकारी दिखाई जा रही है` | | |
| `frontend/src/i18n/strings.ts` | `offlineBanner` (ne) | (time) => `Offline — showing information saved at ${time}` | (time) => `अफलाइन — ${time} मा सुरक्षित गरिएको जानकारी देखाइँदैछ` | | |
| `frontend/src/i18n/strings.ts` | `queuedCheckIn` (hi) | "Saved — will send when you're back online" | 'सहेजा गया — ऑनलाइन होते ही भेज दिया जाएगा' | | |
| `frontend/src/i18n/strings.ts` | `queuedCheckIn` (ne) | "Saved — will send when you're back online" | 'सुरक्षित गरियो — अनलाइन हुनासाथ पठाइनेछ' | | |

## CAP 1.2 export headlines — not yet localized

`backend/app/services/cap.py`'s `headline` and `event` fields (e.g. "Flood warning",
"Glacial lake outburst flood warning", "Landslide warning") are plain English and
used as-is inside all three `<info>` blocks, including the `hi-IN` and `ne-IN` ones.
Only `description`/`instruction` (the alert body) are actually translated per
language today. This is a real gap, not an oversight to review away: before the CAP
export is used for anything beyond a demo, `_EVENT_TEXT` in `cap.py` needs Hindi and
Nepali translations added and reviewed, same as every other row above.
