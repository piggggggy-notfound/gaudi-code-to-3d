# Credits and scope

## Architecture

The studies interpret the work of [Antoni Gaudí i Cornet (1852–1926)](https://sagradafamilia.org/en/antoni-gaudi) and his collaborators. These are independent, stylised models for exploring geometry, materials and light. Dimensions, colours, glazing, settings and camera paths reflect artistic choices. The project has no affiliation with the sites or their museums.

- The [Sagrada Família Schools](https://www.arquitecturacatalana.cat/en/works/escoles-provisionals-de-la-sagrada-familia) study uses a ruled roof, brickwork and a winding wall. See the [structural study of the Schools](https://doi.org/10.3989/ic.2005.v57.i496.461).
- The two suspension scenes explore Gaudí’s experiments for Colònia Güell. The [museum exhibit](https://sagradafamilia.org/en/-/la-basilica-firma-un-convenio-para-difundir-la-maqueta-polifunicular) is a 1983 reconstruction of a lost hanging model. Our own cord network and weight positions are illustrative.
- The nave includes later architectural developments. [Joan Vila-Grau designed the basilica’s stained glass](https://sagradafamilia.org/es/-/la-sagrada-familia-lamenta-la-defuncio-de-joan-vila-grau-autor-dels-vitralls-del-temple-de-la-sagrada-familia). The window patterns here are generated mathematically in [nave.py](src/nave.py). No photographs, scans or traced window artwork are included.

## Licensing

The [MIT license](LICENSE) applies to this project's original software and documentation, including the example renders in this repository. The license covers the rights the contributors can grant. It grants no rights in third-party architecture, artworks, names or trademarks. Check any permissions relevant to your intended use of rendered images or exported models.

The local browser viewer bundles Three.js when you build it. Keep the [Three.js MIT notice](gallery/THREE-LICENSE.txt) with copies of that viewer. Other dependencies are installed separately under their own terms. The Mac renderer uses locally installed system fonts.

## Soundtrack

The [96-second instrumental](audio/gaudi-score.mp3) was generated with [OpenAI Sound](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex) for *Spain Needs Gaudí*. The same recording is available as a lossless WAV in the release. Both are stereo at 48 kHz. The film plays 01:11–01:36 with a fade at each end. The recording is included for use with the project and its rendered films. The software license does not separately relicense the recording.

The original one-minute film also contains other material. Its masters, sound effects, ambient recordings, external meshes and concept art are outside this release. The repository contains no provider credentials or generation jobs. The preview GIF and PNGs are generated from the included procedural studies.
