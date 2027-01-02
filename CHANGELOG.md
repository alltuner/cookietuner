# Changelog

## [0.3.7](https://github.com/alltuner/cookietuner/compare/v0.3.6...v0.3.7) (2027-01-02)


### Miscellaneous Chores

* name All Tuner Labs, S.L. as the copyright holder ([#106](https://github.com/alltuner/cookietuner/issues/106)) ([6413b9a](https://github.com/alltuner/cookietuner/commit/6413b9a5ac872e999e1ed4047f1930f57bb552b8))

## [0.3.6](https://github.com/alltuner/cookietuner/compare/v0.3.5...v0.3.6) (2026-12-28)


### Documentation Updates

* open 0.3.5 on the changelog page with the cryptography floor ([#104](https://github.com/alltuner/cookietuner/issues/104)) ([a87cd77](https://github.com/alltuner/cookietuner/commit/a87cd77962e4b0e9f62c13b3a4432d6caa32e560))

## [0.3.5](https://github.com/alltuner/cookietuner/compare/v0.3.4...v0.3.5) (2026-12-28)


### Bug Fixes

* **deps:** require cryptography 48.0.1 or later, which bundles a fixed OpenSSL ([#99](https://github.com/alltuner/cookietuner/issues/99)) ([b788e04](https://github.com/alltuner/cookietuner/commit/b788e04b62b36877f29d31908534a612e64beb75))


### Miscellaneous Chores

* **deps:** update actions/create-github-app-token action to v3.5.0 ([#94](https://github.com/alltuner/cookietuner/issues/94)) ([1009db9](https://github.com/alltuner/cookietuner/commit/1009db934f4a0cd48d2b79df8e6ee4ee9795d481))
* **deps:** update cryptography, pytest and Pygments in the lockfile for open security advisories ([#98](https://github.com/alltuner/cookietuner/issues/98)) ([6cadefd](https://github.com/alltuner/cookietuner/commit/6cadefd8a7ea5f9310d7c9e47f0709a8218aafd7))
* **deps:** update dependency uv_build to &gt;=0.14.0,&lt;0.15.0 ([#93](https://github.com/alltuner/cookietuner/issues/93)) ([864b7c3](https://github.com/alltuner/cookietuner/commit/864b7c3708eab90be36b419d8a17f4a9bc893916))


### Documentation Updates

* keep the README logo readable on white pages in dark mode ([#92](https://github.com/alltuner/cookietuner/issues/92)) ([3eef8b5](https://github.com/alltuner/cookietuner/commit/3eef8b5088b16d0a1b941dad2bc32f973ffa2d3b))
* use docs kit 0.5.3 ([#86](https://github.com/alltuner/cookietuner/issues/86)) ([c8f499a](https://github.com/alltuner/cookietuner/commit/c8f499a22804e3d354bda48a712e8f7117b6dadf))
* use docs kit 0.5.4 ([#87](https://github.com/alltuner/cookietuner/issues/87)) ([9b063da](https://github.com/alltuner/cookietuner/commit/9b063da9f2debaa368cf5f8002a2db7f8525a1bb))
* use docs kit 0.5.5 ([#88](https://github.com/alltuner/cookietuner/issues/88)) ([449a55f](https://github.com/alltuner/cookietuner/commit/449a55fafde5e6885c1b6962907b0de2e80373b4))
* use docs kit 0.5.6 ([#89](https://github.com/alltuner/cookietuner/issues/89)) ([d51312b](https://github.com/alltuner/cookietuner/commit/d51312b8b18ff52415832925db3768dabddc9bf3))
* use docs kit 0.5.7, with security headers ([#90](https://github.com/alltuner/cookietuner/issues/90)) ([2a606be](https://github.com/alltuner/cookietuner/commit/2a606befc6ef1345a6470a126f444b101f9fa025))
* use docs kit 0.6.0, with the version line and a readable changelog ([#91](https://github.com/alltuner/cookietuner/issues/91)) ([072943c](https://github.com/alltuner/cookietuner/commit/072943c6cd220799eb98c8bbd1aec41e07dd7d3b))


### CI/CD Changes

* run one macOS job on pull requests, the full matrix on main ([#84](https://github.com/alltuner/cookietuner/issues/84)) ([4680615](https://github.com/alltuner/cookietuner/commit/46806155f3fe38c4a68db53da5e0ddc2464c2bdc))
* run the browser tests on the project's macOS VMs, installing a verified Chrome when the runner lacks it ([#103](https://github.com/alltuner/cookietuner/issues/103)) ([fcbb768](https://github.com/alltuner/cookietuner/commit/fcbb768d4114b36fb99b0b681eb2c696f320be79))
* run the five Python versions on main in one macOS job ([#96](https://github.com/alltuner/cookietuner/issues/96)) ([70fb17f](https://github.com/alltuner/cookietuner/commit/70fb17fa224d5465a72d32817d4b36f9c3a47a79))
* run the macOS jobs on the project's own macOS VMs when they have capacity ([#97](https://github.com/alltuner/cookietuner/issues/97)) ([a2b65fc](https://github.com/alltuner/cookietuner/commit/a2b65fcc6a0265a08ac784612364965ee5d07f17))

## [0.3.4](https://github.com/alltuner/cookietuner/compare/v0.3.3...v0.3.4) (2026-12-14)


### Bug Fixes

* report an unreadable Safari cookie file clearly ([#80](https://github.com/alltuner/cookietuner/issues/80)) ([abf99e4](https://github.com/alltuner/cookietuner/commit/abf99e4abe37f9714bd5721b0dd0a03cfe341b25))
* say that --passwords can't read Chrome's folder on macOS 27 ([#81](https://github.com/alltuner/cookietuner/issues/81)) ([acef24e](https://github.com/alltuner/cookietuner/commit/acef24eef2c66317dddc0888ca75f96b8e5276ef))


### Documentation Updates

* rebuild the site on the docs kit ([#79](https://github.com/alltuner/cookietuner/issues/79)) ([6c0deb9](https://github.com/alltuner/cookietuner/commit/6c0deb98e2fea891b4e5d2bfbe1dbbb13d3a97bc))


### CI/CD Changes

* run fewer macOS jobs on pull requests ([#82](https://github.com/alltuner/cookietuner/issues/82)) ([d3f1f1d](https://github.com/alltuner/cookietuner/commit/d3f1f1db153b123c7684052f9e45610a518d7346))

## [0.3.3](https://github.com/alltuner/cookietuner/compare/v0.3.2...v0.3.3) (2026-12-14)


### Miscellaneous Chores

* **deps:** update astral-sh/setup-uv action to v10.4.2 ([#70](https://github.com/alltuner/cookietuner/issues/70)) ([d84d60e](https://github.com/alltuner/cookietuner/commit/d84d60ea254c0add101ea23cff5ca622f45f6073))


### Documentation Updates

* link the sponsor page by its trailing-slash URL ([#71](https://github.com/alltuner/cookietuner/issues/71)) ([a5d7e92](https://github.com/alltuner/cookietuner/commit/a5d7e92def9d1c721d78957ce51d02ec674c1d33))
* use the carved tool logo from brand.alltuner.com ([#75](https://github.com/alltuner/cookietuner/issues/75)) ([51731ce](https://github.com/alltuner/cookietuner/commit/51731ce5b4e7c9fe51f0a5636228c395a81cfa3f))


### CI/CD Changes

* build the docs with just site and deploy with Wrangler ([#74](https://github.com/alltuner/cookietuner/issues/74)) ([7db1838](https://github.com/alltuner/cookietuner/commit/7db18380f0bf8ffc8998f3f6474a8aedd4f4bc13))
* declare GITHUB_TOKEN permissions per job ([#76](https://github.com/alltuner/cookietuner/issues/76)) ([554a679](https://github.com/alltuner/cookietuner/commit/554a6798a2e99211178cd25ef1fa1199234e4bf4))
* read the release app key from the release environment ([#78](https://github.com/alltuner/cookietuner/issues/78)) ([f98447a](https://github.com/alltuner/cookietuner/commit/f98447a578b4f5bc93388bc55c275ea45a318996))
* run release-please with the release app token ([#77](https://github.com/alltuner/cookietuner/issues/77)) ([5e2b935](https://github.com/alltuner/cookietuner/commit/5e2b93593fca88b45d9dbfad079dce7889746850))

## [0.3.2](https://github.com/alltuner/cookietuner/compare/v0.3.1...v0.3.2) (2026-10-15)


### Features

* **capture:** return the browser's identity (user agent, client hints, language) with the cookies ([#68](https://github.com/alltuner/cookietuner/issues/68)) ([e55fdda](https://github.com/alltuner/cookietuner/commit/e55fdda80cfe922245655a7827c382dae223c3c8))

## [0.3.1](https://github.com/alltuner/cookietuner/compare/v0.3.0...v0.3.1) (2026-10-15)


### Bug Fixes

* **capture:** give the sign-in page the keyboard with --passwords ([#65](https://github.com/alltuner/cookietuner/issues/65)) ([f9c84fe](https://github.com/alltuner/cookietuner/commit/f9c84feb5fee49c45fcbf41865342928a22fe679))

## [0.3.0](https://github.com/alltuner/cookietuner/compare/v0.2.4...v0.3.0) (2026-10-15)


### ⚠ BREAKING CHANGES

* **capture:** capture(domain=) is now capture(domains=), taking several; BrowserClosedEarly is renamed CaptureIncomplete; capture failures exit with 3-7 rather than 1.

### Features

* **capture:** flexible completion conditions, chunked cookies, consistent browser exit, clearer errors ([#62](https://github.com/alltuner/cookietuner/issues/62)) ([e16f6f1](https://github.com/alltuner/cookietuner/commit/e16f6f11efb9f633e18b211c92fc6a9bd2c591a8))

## [0.2.4](https://github.com/alltuner/cookietuner/compare/v0.2.3...v0.2.4) (2026-10-15)


### CI/CD Changes

* run the test suite on every supported Python version ([#59](https://github.com/alltuner/cookietuner/issues/59)) ([8a56f60](https://github.com/alltuner/cookietuner/commit/8a56f606cff7a7abd574348b04cd1c9f80a2739f))

## [0.2.3](https://github.com/alltuner/cookietuner/compare/v0.2.2...v0.2.3) (2026-10-15)


### Features

* support every maintained Python version (3.11 to 3.15) ([#57](https://github.com/alltuner/cookietuner/issues/57)) ([b27a538](https://github.com/alltuner/cookietuner/commit/b27a5386be621550394f76ae592cf6263ecd70d3))


### Miscellaneous Chores

* **deps:** update python docker tag to v3.15 ([#50](https://github.com/alltuner/cookietuner/issues/50)) ([fb606f2](https://github.com/alltuner/cookietuner/commit/fb606f266bcc24a36c21731e00384bd2056af356))

## [0.2.2](https://github.com/alltuner/cookietuner/compare/v0.2.1...v0.2.2) (2026-10-15)


### Features

* capture cookies from a throwaway Chrome sign-in ([#55](https://github.com/alltuner/cookietuner/issues/55)) ([62ea678](https://github.com/alltuner/cookietuner/commit/62ea678eef60c36d149aed77e554b2f6093a08d3))


### Miscellaneous Chores

* **deps:** update astral-sh/setup-uv action to v10.3.0 ([#48](https://github.com/alltuner/cookietuner/issues/48)) ([f7e8a78](https://github.com/alltuner/cookietuner/commit/f7e8a78529b715138c38930c6815b9eaa5c3313b))
* **deps:** update dependency uv_build to &gt;=0.13.1,&lt;0.14.0 ([#49](https://github.com/alltuner/cookietuner/issues/49)) ([c49517c](https://github.com/alltuner/cookietuner/commit/c49517c3aa8e7db82cb25c65e40401ec50b12932))

## [0.2.1](https://github.com/alltuner/cookietuner/compare/v0.2.0...v0.2.1) (2026-10-13)


### Bug Fixes

* **chrome:** report macOS permission denials instead of crashing ([#52](https://github.com/alltuner/cookietuner/issues/52)) ([669f116](https://github.com/alltuner/cookietuner/commit/669f116329ed4428a0c3a161e3e4c42fe0e43cf2))

## [0.2.0](https://github.com/alltuner/cookietuner/compare/v0.1.7...v0.2.0) (2026-10-09)


### ⚠ BREAKING CHANGES

* --domain / get_cookies(domain=...) no longer does partial matching.

### Features

* match cookie domains exactly instead of by substring ([#46](https://github.com/alltuner/cookietuner/issues/46)) ([3580b98](https://github.com/alltuner/cookietuner/commit/3580b98816409aa5ab79d02f4c27a4e8646dc24e))

## [0.1.7](https://github.com/alltuner/cookietuner/compare/v0.1.6...v0.1.7) (2026-10-07)


### CI/CD Changes

* review Renovate PRs with claude-review ([#44](https://github.com/alltuner/cookietuner/issues/44)) ([a6dc110](https://github.com/alltuner/cookietuner/commit/a6dc110b1b119f7a5e2f12b596e90d14c858ab76))

## [0.1.6](https://github.com/alltuner/cookietuner/compare/v0.1.5...v0.1.6) (2026-10-06)


### Miscellaneous Chores

* keep uv.lock version in sync on release ([#42](https://github.com/alltuner/cookietuner/issues/42)) ([2419aac](https://github.com/alltuner/cookietuner/commit/2419aac95eef66d0f13ccd346848e2b68c516776))

## [0.1.5](https://github.com/alltuner/cookietuner/compare/v0.1.4...v0.1.5) (2026-10-06)


### Features

* **site:** publish through the fleet's registry instead of GitHub Pages ([#36](https://github.com/alltuner/cookietuner/issues/36)) ([d77ceee](https://github.com/alltuner/cookietuner/commit/d77ceee87e52f4c4230e79249292fe25b733aa66))


### Miscellaneous Chores

* **deps:** update actions/checkout action to v7 ([#31](https://github.com/alltuner/cookietuner/issues/31)) ([bc460b0](https://github.com/alltuner/cookietuner/commit/bc460b097d7851f187b5c5f027af57d8bda19351))
* **deps:** update astral-sh/setup-uv action to v10 ([#35](https://github.com/alltuner/cookietuner/issues/35)) ([f976cb8](https://github.com/alltuner/cookietuner/commit/f976cb8654268a805b0812b5c5a05d4546eb126a))
* **deps:** update dependency uv_build to &gt;=0.12.23,&lt;0.13.0 ([#34](https://github.com/alltuner/cookietuner/issues/34)) ([8b45241](https://github.com/alltuner/cookietuner/commit/8b4524199b839162a26ced8c78b6d810ca580e2d))
* drop the GitHub Pages jobs from the release workflow ([#38](https://github.com/alltuner/cookietuner/issues/38)) ([9577649](https://github.com/alltuner/cookietuner/commit/9577649b590d2f344b9c78fc067c5caea6a569a1))
* refresh stale uv.lock ([#41](https://github.com/alltuner/cookietuner/issues/41)) ([7afd563](https://github.com/alltuner/cookietuner/commit/7afd563adb7c94fb7e7702a58fb878f276a9830d))
* use hello@alltuner.com as author email ([#39](https://github.com/alltuner/cookietuner/issues/39)) ([a2ea259](https://github.com/alltuner/cookietuner/commit/a2ea259dd3fde3f034b3af6a9a6c8e1ec7e81e90))


### CI/CD Changes

* skip claude-review on bot PRs ([#40](https://github.com/alltuner/cookietuner/issues/40)) ([3deb1f0](https://github.com/alltuner/cookietuner/commit/3deb1f0c48a315fe5ecae064c7609b6a721c6c9c))

## [0.1.4](https://github.com/alltuner/cookietuner/compare/v0.1.3...v0.1.4) (2026-05-04)


### Miscellaneous Chores

* **deps:** update actions/configure-pages action to v6 ([#20](https://github.com/alltuner/cookietuner/issues/20)) ([de4d61d](https://github.com/alltuner/cookietuner/commit/de4d61d725f40e1e69c2238b3c18fe78e7250b00))
* **deps:** update actions/deploy-pages action to v5 ([#19](https://github.com/alltuner/cookietuner/issues/19)) ([7249723](https://github.com/alltuner/cookietuner/commit/72497237aa444ed580c0736301647fac475bf95e))
* **deps:** update actions/upload-pages-artifact action to v5 ([#21](https://github.com/alltuner/cookietuner/issues/21)) ([f249453](https://github.com/alltuner/cookietuner/commit/f24945353383a84aeda0fb532221d2ce609e8604))
* **deps:** update astral-sh/setup-uv action to v8 ([#22](https://github.com/alltuner/cookietuner/issues/22)) ([9d62f2f](https://github.com/alltuner/cookietuner/commit/9d62f2f43b541dc8f13cfb047f93ef289e944972))
* **deps:** update dependency uv_build to &gt;=0.11.2,&lt;0.12.0 ([#18](https://github.com/alltuner/cookietuner/issues/18)) ([38464ad](https://github.com/alltuner/cookietuner/commit/38464ad49db8a185494dea8fe57aba6d48ae77f3))
* **deps:** update github artifact actions ([#14](https://github.com/alltuner/cookietuner/issues/14)) ([8ef33aa](https://github.com/alltuner/cookietuner/commit/8ef33aaa7a7541ca7381f081998f7276d3be7247))
* **deps:** update googleapis/release-please-action action to v5 ([#24](https://github.com/alltuner/cookietuner/issues/24)) ([75dd0fb](https://github.com/alltuner/cookietuner/commit/75dd0fb2b1d94858febb8de5425a4897c4afa48b))


### Documentation Updates

* add support section and FUNDING.yml ([#15](https://github.com/alltuner/cookietuner/issues/15)) ([6f036f2](https://github.com/alltuner/cookietuner/commit/6f036f297cac3b403658e79c73d7d7a693a8a867))
* move License above Support so Support sits next to the footer ([#29](https://github.com/alltuner/cookietuner/issues/29)) ([c7a56d5](https://github.com/alltuner/cookietuner/commit/c7a56d5de34b1e7fbdcb75410b6484696712e134))
* standardize README to alltuner brand structure ([#28](https://github.com/alltuner/cookietuner/issues/28)) ([56c61e4](https://github.com/alltuner/cookietuner/commit/56c61e4e14a85786fd9e6a443c09cb89afa96ca8))


### CI/CD Changes

* allow revert as a conventional PR title type ([#27](https://github.com/alltuner/cookietuner/issues/27)) ([b059e5f](https://github.com/alltuner/cookietuner/commit/b059e5fbf21dbd71594d7f7530805aa2758675af))
* validate PR titles as conventional commits ([#26](https://github.com/alltuner/cookietuner/issues/26)) ([ee8b40f](https://github.com/alltuner/cookietuner/commit/ee8b40f2fdaa2358c238e3e8c26b429945c0798c))

## [0.1.3](https://github.com/alltuner/cookietuner/compare/v0.1.2...v0.1.3) (2026-02-06)


### Miscellaneous Chores

* **deps:** update dependency uv_build to &gt;=0.10.0,&lt;0.11.0 ([#11](https://github.com/alltuner/cookietuner/issues/11)) ([01bb51d](https://github.com/alltuner/cookietuner/commit/01bb51d8924ccd283da69ee07c8e49b1d31a4d8e))


### Documentation Updates

* apply All Tuner Labs corporate MkDocs style ([#12](https://github.com/alltuner/cookietuner/issues/12)) ([1ef9b56](https://github.com/alltuner/cookietuner/commit/1ef9b568263c6aa76be5a8b253ce0b322fa66ced))

## [0.1.2](https://github.com/alltuner/cookietuner/compare/v0.1.1...v0.1.2) (2026-02-04)


### Miscellaneous Chores

* **deps:** update astral-sh/setup-uv action to v7 ([#8](https://github.com/alltuner/cookietuner/issues/8)) ([192ff96](https://github.com/alltuner/cookietuner/commit/192ff96931618749a17b74baf66059838c30b76c))
* **deps:** update github artifact actions ([#9](https://github.com/alltuner/cookietuner/issues/9)) ([02dee87](https://github.com/alltuner/cookietuner/commit/02dee87ab7d442bd9a940f7323e313acb75cfccf))

## [0.1.1](https://github.com/alltuner/cookietuner/compare/v0.1.0...v0.1.1) (2026-01-27)


### Miscellaneous Chores

* Add Claude Code GitHub Workflow ([#3](https://github.com/alltuner/cookietuner/issues/3)) ([8a9f149](https://github.com/alltuner/cookietuner/commit/8a9f14939f2c6584d0718b2ef8bd32c605d358b3))
* **deps:** update actions/checkout action to v6 ([#5](https://github.com/alltuner/cookietuner/issues/5)) ([fb54581](https://github.com/alltuner/cookietuner/commit/fb545815a8bdd5f6d2321968a8ffb6edd7a8d138))
* **deps:** update actions/upload-pages-artifact action to v4 ([#6](https://github.com/alltuner/cookietuner/issues/6)) ([6604784](https://github.com/alltuner/cookietuner/commit/6604784b01413f1503e0b6166a5e082ae4073f17))


### CI/CD Changes

* Add release-please for automated releases ([#2](https://github.com/alltuner/cookietuner/issues/2)) ([9a09f19](https://github.com/alltuner/cookietuner/commit/9a09f19d7e301c874a1cbf1eed1ebb4419e7d270))
