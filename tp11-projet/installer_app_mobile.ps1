# Cree le projet Expo (etape 10) puis y recopie les fichiers deja ecrits
# (App.js, src/config.js, src/service.js, essai.mjs). A lancer depuis tp11-projet.
$ErrorActionPreference = "Stop"
Rename-Item app_mobile app_mobile_sources
npx create-expo-app@latest app_mobile --template blank
Copy-Item app_mobile_sources\App.js, app_mobile_sources\essai.mjs app_mobile\ -Force
Copy-Item app_mobile_sources\src app_mobile\ -Recurse -Force
Remove-Item app_mobile_sources -Recurse
Set-Location app_mobile
npx expo install react-dom react-native-web
Write-Host "Pret : npm run web (port 8081)"
