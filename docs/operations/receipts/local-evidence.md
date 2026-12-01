# Evidencia en custodia local

Las huellas de bytes identifican artefactos custodiados. Las huellas de localizador permiten identificar una referencia interna sin publicar su dirección ni presentarla como comprobación del contenido.

Las huellas de manifiesto se calculan sobre el JSON compacto UTF-8 de pares ordenados de ruta relativa y SHA-256 del anexo. El manifiesto nominal permanece en custodia local.

## Dependencias del corpus local

La resolución de proformas y la reconstrucción de citas físicas para fragmentos antiguos requieren un registro local de identidad, pasajes y páginas. La verificación de pasajes requiere además los PDF originales y fragmentos con huellas concordantes. La aplicación conserva su comportamiento de ausencia de registro al cargar un repositorio sin ese insumo.

Los casos nuevos de generación se conservan en un módulo sintético separado. El archivo histórico de fixtures queda como dependencia del módulo sintético en el checkout base. El módulo nuevo se recoge con pytest y requiere una invocación explícita si se usa el listado fijo de release. Las pruebas unitarias de análisis y citas pueden ejecutarse con datos sintéticos. La regresión de Renta con el manejador de Gradio requiere el verificador y las entradas de lote, fragmentos, PDFs y recibos fijados localmente. La regresión acumulativa requiere sus recibos fijados, corpus local y guardia de ejecución en frío. Esas corridas corresponden a una fase local separada.

## Referencias

<a id="referencia-69b8baed8d1567d8"></a>

- **Recibo original · 2026-11-26 · Páginas físicas en las citas de Protección Digital Empresas.** SHA-256 de bytes cotejados `69b8baed8d1567d877badd29048a62d838aa72d6dfa97dc4e754c737130c9208`.

<a id="referencia-5a6a7b339a8eb098"></a>

- **Recibo original · 2026-11-26 · Vista previa de las citas de gastos forenses en Q3.** SHA-256 de bytes cotejados `5a6a7b339a8eb098d4df0df1dbf171896ac7e1d1b48c1eebe5a19038200a4746`.

<a id="referencia-bcf63ba384d379b0"></a>

- **Recibo original · 2026-11-26 · Recibo local de recuperación de Protección Digital Empresas.** SHA-256 de bytes cotejados `bcf63ba384d379b0dad275c1ba3f28a45727c8b800d4f59447e9a84af5490cf5`.

<a id="referencia-4a89831cb0ea6229"></a>

- **Recibo original · 2026-11-27 · Recibo de Renta Diaria por proforma.** SHA-256 de bytes cotejados `4a89831cb0ea622947e680284b2ba623c5eaa2d3f52d0def34ffdb978a64979f`. SHA-256 del manifiesto de anexos `dec3aed3a9731ef8e6e0e8184c2a4a9429c187021f1d02d630f4dc8d557c152e`.

<a id="referencia-31ac1bcbb853e65f"></a>

- **Recibo original · 2026-11-30 · Regresión acumulativa del corpus local de Yini.** SHA-256 de bytes cotejados `31ac1bcbb853e65f19eff708f7b3b0a280b14e8cf1633d21adbc4111a5941cb2`.

<a id="referencia-8e49a7bd7d61e264"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Complemento de identidad del caso.** SHA-256 de bytes cotejados `8e49a7bd7d61e2643e0a64e32f85fd8b830c1b0109249b2679bd10fc86eb1b07`. SHA-256 del manifiesto de anexos `1b17d726961fdb7dcda8ad34e09b91a5e4824a131dfac9d699635b4ccc4d7e35`.

<a id="referencia-0a5ee4fe26efd22f"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Identidad de producto descartada o incierta.** SHA-256 de bytes cotejados `0a5ee4fe26efd22fc90149fe1c192506d68daf1a186860d39d86b4fc9179ce07`. SHA-256 del manifiesto de anexos `a6bd57ca8c933b307b825435ab01143f9eea6362fea7a76212d45c3425398667`.

<a id="referencia-89b6b9083ef7c8fc"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Corrección C1 de la evidencia.** SHA-256 de bytes cotejados `89b6b9083ef7c8fcf67c65c675158d823182c6ac2938dbbfe230cb85d3cf1911`. SHA-256 del manifiesto de anexos `636afe992ba1eff658ed7574fb079cf9a4da23b632d9229ba85c6192f47b3e28`.

<a id="referencia-acfe301c328a8356"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Corrección local del alcance de inspección.** SHA-256 de bytes cotejados `acfe301c328a8356e53e8957ba86cfd75a0c05b00d5daf727520ae9736261531`. SHA-256 del manifiesto de anexos `3a47a2bd5c594b2afb739c8dddf1a9e4e61de411e585e738acf662e7225d606d`.

<a id="referencia-d4b458d91f15ce63"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Referencia explícita a la póliza.** SHA-256 de bytes cotejados `d4b458d91f15ce63f5da8d0a2a27b57783c43ec13de6bf4fe2086fa6a946d62d`. SHA-256 del manifiesto de anexos `2f918987caef7336ceb8cc397585f6254e3fed411bff55326cbb36ec6acd8642`.

<a id="referencia-e5167984bbc4bf13"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · P2 contexto de producto.** SHA-256 de bytes cotejados `e5167984bbc4bf1376c0c07ef18f74d2bb0a067f97e584642ceae7b32088cc87`. SHA-256 del manifiesto de anexos `a786410ec1ed582d60756e5a758114bfe4a7aecbbeb726544a7f9b7c0db75428`.

<a id="referencia-a0d52ca5cba277ea"></a>

- **Recibo original · 2026-11-30 · RC Talleres y Hoteles · Dos regresiones de abstención.** SHA-256 de bytes cotejados `a0d52ca5cba277ea9017e84dc516d139693361ab81b9a2aa3e0706c151f2aac1`. SHA-256 del manifiesto de anexos `29a9911a6f426c53eced916a8c28ca3d5d0708791ebac1c35a0090ea402458e5`.

<a id="referencia-8eda605fb1703239"></a>

- **Recibo original · 2026-11-30 · RC Talleres, Hoteles y Veterinarios · Seguimiento de los cuatro P2.** SHA-256 de bytes cotejados `8eda605fb1703239868cf6220c886070db51d4c8e62df98e33fbc5edada8b748`. SHA-256 del manifiesto de anexos `c2ce0b0339870d8da8034b38a1c0568786e5bd2e041a938b8760fd8f6b2760c9`.

<a id="referencia-3d0d3bad871284c7"></a>

- **Recibo original · 2026-11-30 · RC Talleres, Hoteles y Veterinarios · Corrección de los cuatro P2.** SHA-256 de bytes cotejados `3d0d3bad871284c7805998be4198c3de701d4c32827c1362c4be5f6bfbaae0aa`. SHA-256 del manifiesto de anexos `2fc5dc0bed4e2360399fb3d522ce29c28a04c65dfcefe1f175ebd648203099b3`.

<a id="referencia-ef012182c1fb86ca"></a>

- **Recibo original · 2026-11-30 · RC Talleres, Hoteles y Veterinarios · Recuperación local.** SHA-256 de bytes cotejados `ef012182c1fb86caf1c10830e46ec8132203d1215707f3c3c14eb9187d74a508`. SHA-256 del manifiesto de anexos `75d888e7ad615eade2343d7c0527062db6d9d2679bf8ad1328c49356f24c7784`.

<a id="referencia-9b74ba0e1382eb89"></a>

- **Recibo original · 2026-11-30 · RC Parqueaderos · Producto nombrado y selección por envío.** SHA-256 de bytes cotejados `9b74ba0e1382eb89d8645122bdcb68246513cc09558f63ac94c9b560ddcf7196`. SHA-256 del manifiesto de anexos `360805166cdacdd6bdfe5b76c4a57ecd0d661ae57a76e777ad55e84ad3500ebf`.

<a id="referencia-e3cd15673b080127"></a>

- **Recibo original · 2026-11-30 · Revalidación local de Renta Diaria en el corpus acumulado.** SHA-256 de bytes cotejados `e3cd15673b080127e0da5388dc27c1e78cfc260e66fdc712f1cbe1999c21bdd0`.

<a id="referencia-69a3a917f8e27492"></a>

- **Recibo original · 2026-12-01 · RC Talleres, Hoteles y Veterinarios · Complemento coordinado de amparos.** SHA-256 de bytes cotejados `69a3a917f8e27492aec79c5de7537024b663c4a7f28b05f056f0e51cb85682b7`. SHA-256 del manifiesto de anexos `cd0aadcd854b3685ba25e26dfbb84484ccd7bafd7e0c4d6e5020ee2fd6eda501`.

<a id="referencia-3a60ed36802d6b58"></a>

- **Recibo original · 2026-12-01 · RC Talleres, Hoteles y Veterinarios · Respaldo del amparo solicitado.** SHA-256 de bytes cotejados `3a60ed36802d6b58b6c057534dff4e7631f1b66293a941d8e9aa6a12c65e8ea2`. SHA-256 del manifiesto de anexos `f39e5495ef238e66599e8747bb89307720185fecbf7a703672c3e1df852542f7`.

<a id="referencia-5dce2b2ad3a109c6"></a>

- **Artefacto operativo local · Registro local de citas físicas e identidad documental.** SHA-256 de bytes cotejados `5dce2b2ad3a109c6416f51e0b8b738c2b96fc1dbc0d7cf0c9724632e95f925cf`.

<a id="referencia-fa6defbcbfbb0010"></a>

- **Artefacto operativo local · Verificador de regresión del corpus local con entradas fijadas.** SHA-256 de bytes cotejados `fa6defbcbfbb0010218f384b1ee8b3c34b676973f362bfc03f648d1705d11c4a`.

<a id="referencia-5e471d0b6949650e"></a>

- **Artefacto operativo local · Regresiones de generación con material histórico del corpus.** SHA-256 de bytes cotejados `5e471d0b6949650ed54a637aa324bef15abae5e5199be8f167df31f2002b3c9b`.

<a id="referencia-08cd3a8bc189eb70"></a>

- **Prueba bajo custodia · Regresión de Renta con los PDF, fragmentos y recibos locales.** SHA-256 de bytes cotejados `08cd3a8bc189eb705623dad2c9fbed1e686be2a7937819dc2efcd10becc2c39f`.

<a id="referencia-bf0e2917914ecc1e"></a>

- **Especificación en custodia · Criterios documentales fijados de las tres consultas de Protección Digital Empresas.** SHA-256 de bytes cotejados `bf0e2917914ecc1e8ec64b0cd025f865d735974e4a2cd9463f726547a5b9b094`.

<a id="referencia-1733a3a9c6c78ef0"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `1733a3a9c6c78ef0f7ee671bbc614061899e91317489e01c12be335840e5d3b8`.

<a id="referencia-8e1dcb0640de6908"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `8e1dcb0640de6908b8d34603f5a120bcc3dc9aac8151aa533d620174b229c903`.

<a id="referencia-bdb82f3468b2796a"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `bdb82f3468b2796a1a2616511a1b21c4549a125db6e6456c8ec3ba61c5296317`.

<a id="referencia-d315ff1df5108e02"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `d315ff1df5108e02cbcdc63316a2e4dc2e62c4cfc1305a4e069359f9263ac624`.

<a id="referencia-c38d9c6bd77f040c"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `c38d9c6bd77f040ca037d8c330a78c410804cdb211f8e592a5c38307084d0cfe`.

<a id="referencia-8b1796126004d77b"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `8b1796126004d77b09b3d360c75b24f0b188923056d1dcb1f8d669edcf9393af`.

<a id="referencia-a7d5736b16dc4385"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `a7d5736b16dc4385e09af986d8e3ef380c0b1d3fd7ba2842b1a38e5b7cdaacd7`.

<a id="referencia-a8b470763772a8a9"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `a8b470763772a8a9adce1b0fd91e5a010d57bf0d32caad63ef6abd5030790071`.

<a id="referencia-35780feb11644864"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `35780feb1164486423be1cda2d486d00773d1ebad27248cc1129b53708826f59`.

<a id="referencia-5fd46f87fc601b37"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `5fd46f87fc601b3771c29b247c7e2a6c0c8b1ac6672c8c2c5807fdcc207b4e59`.

<a id="referencia-867c37f0e981d231"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `867c37f0e981d23120d41f267f1fd1eccda058839ece491123f872f419ff734a`.

<a id="referencia-70461e809614e2b5"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `70461e809614e2b51749af30b68ec33e8de3a12d85168b04484e1ad7688cb776`.

<a id="referencia-9d18d116f90a903d"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `9d18d116f90a903d0412536b6d9191029e9c8d855522ff98a3da922e84bb9df9`.

<a id="referencia-dd82477a22dbcab6"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `dd82477a22dbcab67f71760c1fe786f0dda9eca183ceeb36c7c3f400c13ed747`.

<a id="referencia-647be7b3422a0e6b"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `647be7b3422a0e6bf9fe7978073da61e7c8323e2e8a8b8cf151637a4725aac6a`.

<a id="referencia-6bf39df912a6a618"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `6bf39df912a6a61830c6e683074bd9dddd4397a2867ff592b9c371d4b28b0d99`.

<a id="referencia-0844274b698f569b"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `0844274b698f569b5e3bcd7210c088ee907a26c8a250fad96460e05409a34b9b`.

<a id="referencia-cc4594ea6eb1b943"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `cc4594ea6eb1b943f5a6bf1e4544ef89eb8e9d56ea6ed78866343f59475c3387`.

<a id="referencia-fcf559dcbc98478a"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `fcf559dcbc98478a6683fb5a2290bfd8a5c7067e6c65fe540db8c8644ca05afe`.

<a id="referencia-35bc7203241d2823"></a>

- **Identificador documental local · Fuente mencionada en el historial de recuperación.** SHA-256 de localizador `35bc7203241d2823c9785adad0318d1be0dffa9e2eec20410b56499ba3b93669`.

<a id="referencia-23e949e494255296"></a>

- **Artefacto operativo local · Artefacto de preflight en custodia local.** SHA-256 de bytes cotejados `23e949e4942552968e0c31e2084af5d0b30a5f121d3ec88cb4ff03a6571675b1`.

<a id="referencia-4311928311422fb9"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `4311928311422fb98e47dbbc83b82be77179c58b1e542a9e35484b3b6db8cc13`.

<a id="referencia-6661fd9d169ccfcc"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `6661fd9d169ccfcc4b15060e2b8a09100857945f84efd8c8a82d19d7383d8eff`.

<a id="referencia-72f3bae7162cd918"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `72f3bae7162cd9182c55abf47e69fc8b7b7891ce52f754af83f4efe7d8b3357e`.

<a id="referencia-2c37db831ddc6879"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `2c37db831ddc6879acebd83a842c3f37aa047f5b482bd85aae19f1e716eb31d4`.

<a id="referencia-4d6bea85cd72a000"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `4d6bea85cd72a0003093059048ce2e2cb8237cf6d9e40d15cdf7f3d231468251`.

<a id="referencia-cdf35ba9b12cbeaf"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `cdf35ba9b12cbeaf455d0f3e87b5c096b591f6048c533cde7cadfdaf768ae90d`.

<a id="referencia-2eca894aa0a6762b"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `2eca894aa0a6762b87e9f937aa13c436e11d324d20e8d590cd1c474a8fc5261c`.

<a id="referencia-8930400f70a77703"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `8930400f70a77703847c7657e3ab9388ff2af8f0d845e8d8310e59d7ba5d4972`.

<a id="referencia-c95acfc93d699b76"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `c95acfc93d699b763682f1d11bdb6f9b30fa3f471f966e13be39b3fe45d61852`.

<a id="referencia-98e1e5315514f113"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `98e1e5315514f1135ded57c5c0c5a833ae3885f2a403fad04c65646581b14cbf`.

<a id="referencia-6a1187a6e2e58731"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `6a1187a6e2e58731ab41fe225588ef16656aa85a08440b2033bf5206453bf098`.

<a id="referencia-b6936bd8177e4b85"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `b6936bd8177e4b85b19b7616211f302dbb44a942f2720fa4aaf8dbe1687d486e`.

<a id="referencia-0bffcdf45e16f000"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `0bffcdf45e16f00046572ad3cf085c1f5fd91c499440f8df0cb68b6298c357fc`.

<a id="referencia-33ad037293710fd6"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `33ad037293710fd66a91ddc320b144c2c04e5f29d1fe2cebaa367f59ebe9e587`.

<a id="referencia-9eeda9539bb78692"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `9eeda9539bb786923596bb0c6e49815f172e53d00e015bdf7496dde9adea1f21`.

<a id="referencia-462645a0dc4de478"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `462645a0dc4de478c439823d78097714c6866f912cd051d4c11fbb8e123cda19`.

<a id="referencia-f960169740dee05d"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `f960169740dee05d4d47f577e53d5d40ddbe737fcf5c7203167fbbfbd510ca13`.

<a id="referencia-13b44d1f68ca6da8"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `13b44d1f68ca6da85307a828de166ba833f3305890e03c14b91f11e6c152d209`.

<a id="referencia-85de223151a31fad"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `85de223151a31fadc9ae9bc6ba1814160ac450368d95a92f516ca693f0db83f7`.

<a id="referencia-27cf7d03d3ede433"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `27cf7d03d3ede43379e0e2f9269115335215dba6fa129f2eee72bdb21d3eb1d9`.

<a id="referencia-b97a73a3b5dc4ce5"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `b97a73a3b5dc4ce50c4e5cf287b730afa98d00690bef150dc23e7be87e034bef`.

<a id="referencia-f55be2b196fc6fd1"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `f55be2b196fc6fd1d52356ed737792ff5527db49efd573d64bb7ee2fe13efffe`.

<a id="referencia-6708ddf9f1ae5171"></a>

- **Evidencia local · Constancia histórica en custodia local.** SHA-256 de localizador `6708ddf9f1ae517115236baa94d1d759a8bd41ef64bf33686bae2a5d07d8b583`.

<a id="referencia-b3cb4aabbeec5867"></a>

- **Evidencia local · Constancia histórica en custodia local.** SHA-256 de localizador `b3cb4aabbeec5867f09d29fcf5fba11381e5b1eaf22baeb8a377018485090d4b`.

<a id="referencia-01abc1639d140f63"></a>

- **Evidencia local · Constancia histórica en custodia local.** SHA-256 de localizador `01abc1639d140f63eeb94b56fc0e6c29ee9866d3ef14068a3bcaf722702abd60`.

<a id="referencia-f0139ece749fe783"></a>

- **Evidencia local · Constancia histórica en custodia local.** SHA-256 de localizador `f0139ece749fe78370e06e7db1b4e4438d4c2309aa7fd7b3e8200f6c086a2ea8`.

<a id="referencia-0c550aaab3d904fa"></a>

- **Evidencia local · Constancia histórica en custodia local.** SHA-256 de localizador `0c550aaab3d904fa077732db75652d958cd82f61c52a0ec0c35d968ad9737da0`.

<a id="referencia-9af06633093dc37d"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `9af06633093dc37d629493fb58d46c72a6146eae4603f1b708c78d8b4124c048`.

<a id="referencia-eaaccbcff3fd78f9"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `eaaccbcff3fd78f933244e05a1d7125ceb05c600dac2353c9c10519f292b7e30`.

<a id="referencia-03ed79ef4da75cf4"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `03ed79ef4da75cf457abc5aa88ad0e70abe099f20f5bca3c45a847a618d3fe5e`.

<a id="referencia-1262f7a0e80096fe"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `1262f7a0e80096fe09e02b100cb1b31840d6c7a4cc9de0312cee339ea925f587`.

<a id="referencia-198241790c0e0ee6"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `198241790c0e0ee648f12d2170b44cd5e53569db89f18f896679b873ee3c5a79`.

<a id="referencia-97784613d7537b00"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `97784613d7537b00039f2f834a8d354873dc12ef831b6ec42c68d6d4167a7b7c`.

<a id="referencia-a29d9db7261de2a8"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `a29d9db7261de2a868bbddf5949fe15f17bd68fef6fec60a6c75ff884647cd39`.

<a id="referencia-4bc2ee36d0c758a4"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `4bc2ee36d0c758a426377093652c54e1dbfb43c77004adbe6780d8a1c59bb949`.

<a id="referencia-01c289b6ed384cdc"></a>

- **Referencia interna · Constancia interna de la decisión o revisión citada.** SHA-256 de localizador `01c289b6ed384cdc0dbf81bb799bcfc15531585a01c5e4810ff657ce6db3a9ed`.

<a id="referencia-99a07c0b52352186"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `99a07c0b523521863289eec2508f512f66168514bb1eeb4b904f2944277a22ad`.

<a id="referencia-705c93f6d767253f"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `705c93f6d767253f7a3967d4abf6cd95255de345d487d1c21a0544e5416f6a21`.

<a id="referencia-0e6a8a2bd99aa5cd"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `0e6a8a2bd99aa5cdac9a6f90ea8e74d32729abd5156456db6684b99a9b66a911`.

<a id="referencia-3f566efc384c90e7"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `3f566efc384c90e7b4a978fd442c725f1360a8f9b34b6f55c0352a795d3f9d1d`.

<a id="referencia-acb89aca365b6b82"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `acb89aca365b6b82a32893ffab4def33d1a5385f3756901c9f4924f689c76e69`.

<a id="referencia-a48028803e017a4f"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `a48028803e017a4f045b0b7760699d9ec774f7c80292b61575a44272c110ef70`.

<a id="referencia-897d1122ad5c5b51"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `897d1122ad5c5b51e7a0c6577862108464f7be169beacaf0b64df636f7fcc466`.

<a id="referencia-9182678af7bca8e7"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `9182678af7bca8e7548c4921b130cb93345813ce4a358fd231fee0244a1521fd`.

<a id="referencia-660435087cbb40f9"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `660435087cbb40f9ad696a99d8cb2f0806efe2b6b3cb4164fc97af08267170ec`.

<a id="referencia-5d2ebfb28581edcc"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `5d2ebfb28581edcca76ef3edb26f1ec9ffbed50ac3b80be9e73e268651857530`.

<a id="referencia-4ee34c52142a88c3"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `4ee34c52142a88c36f180c3c0d249b5bb6ac94f7c9226e96f62d5f50d499890c`.

<a id="referencia-c453aee99093ca3e"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `c453aee99093ca3ea2bad1015d1fef71f4bbe313d24cc095b28b9354c409e4c4`.

<a id="referencia-ee87dd4d4bb353b7"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `ee87dd4d4bb353b70802b848c320b29c72f2224fef0e8f14e5e28a6663c38eb4`.

<a id="referencia-965638037672f2d2"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `965638037672f2d2b6d76158aacde993e4a6538ab7920fa89daae251215010c9`.

<a id="referencia-0321dc6b96969e51"></a>

- **Referencia interna · Identificador de la ejecución o decisión citada.** SHA-256 de localizador `0321dc6b96969e51633d5b2a37edfda516623c682ef45e52bd0e222207f54bf8`.

<a id="referencia-39aaf09d0d39d568"></a>

- **Evidencia del corpus local · Artefacto de la verificación local citada.** SHA-256 de bytes cotejados `39aaf09d0d39d568999c04771e9fae029c990f677f7139385cc7085cdcbc7f51`.

<a id="referencia-13bc1aa3aef93485"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `13bc1aa3aef93485423dbe769b67ce1dd9b1dbb2478ee028974aad528d6b1443`.

<a id="referencia-7cadc96ebe66310d"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `7cadc96ebe66310d69ed0ed5049acf214bf7a181a08c1eac61016841cd4dc81b`.

<a id="referencia-7f0534bc0b8d510d"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `7f0534bc0b8d510d4a4bf818ed215ea11e72462fa9560d1dd7ca4e8154e45fa6`.

<a id="referencia-32a81a45e01e6ddd"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de bytes cotejados `32a81a45e01e6dddcc981d1673ddf401db6236c90486762fc86ab8017be8625e`.

<a id="referencia-b67ba9e7e7289674"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de localizador `b67ba9e7e728967486fcbe7b498cf615f18244b2273253b8b92af05579fbe74c`.

<a id="referencia-20b913bdd4667500"></a>

- **Evidencia local · Evidencia operativa de la comprobación citada.** SHA-256 de localizador `20b913bdd46675001bd148267e9258e70c374fc2f0bd41d0e31ed15c2fc9e4c2`.
