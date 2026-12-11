---
title_pt: "SOI: um instrumento portátil para técnicas fotoacústicas e fototérmicas"
title_en: "SOI: a portable instrument for photoacoustic and photothermal techniques"
summary_pt: "Uma placa STM32, um fotodiodo e um microfone MEMS fazem, em software, o trabalho de um lock-in e de um chopper. O código é aberto."
summary_en: "An STM32 board, a photodiode and a MEMS microphone do, in software, the job of a lock-in amplifier and a chopper. The code is open source."
youtube: b1NL5iRY_ao
tags: [instrumentacao, fototermica, para-estudantes]
---

<div class="pt">

O SOI é um instrumento desenvolvido no Laboratório de Ciência e Tecnologia de Materiais (LCTM), da UTFPR, Campus Pato Branco. Ele foi pensado para medidas fotoacústicas e fototérmicas em bancadas de pesquisa e de ensino, onde um conjunto de laser, chopper, amplificador lock-in e computador costuma ocupar espaço e exigir vários equipamentos separados.

No SOI, uma placa STM32 Black Pill modula o laser e adquire, de forma síncrona, a luz, medida por um fotodiodo OPT101 com amplificador de transimpedância integrado, e o som, captado por um microfone MEMS digital INMP441. A detecção lock-in é feita em software, em Python, nos dois canais. A placa também controla um chopper mecânico feito com uma ventoinha de computador, que permite modular em frequências mais altas.

No vídeo, o SOI é apresentado e uma medida fotoacústica é acompanhada do início ao fim, usando uma amostra de aço inox: a montagem, a interface de controle, a varredura em frequência, a calibração e o uso do chopper mecânico. A mesma base permite medidas ópticas e acústicas, e abre caminho para outras técnicas fototérmicas, espectroscopia óptica e medida de decaimento de luminescência. Os resultados mostrados são preliminares e fazem parte de um artigo em preparação.

**Para saber mais**

- [Código, firmware, documentação e exemplos](https://github.com/mbelancon/SOI) (licença GPL-3.0)
- [O SOI na página de instrumentação](/#soi)
- Contato: marcosbelancon@utfpr.edu.br

Agradecimentos: CNPq (processos 304060/2023-2, Bolsa de Produtividade em Pesquisa, e 402473/2023-0, Projeto Universal), CAPES, Finep, Fundação Araucária e UTFPR.

</div>

<div class="en">

SOI is an instrument developed at the Materials Science and Technology Laboratory (LCTM), at UTFPR, Pato Branco Campus. It was designed for photoacoustic and photothermal measurements in research and teaching labs, where a setup of laser, chopper, lock-in amplifier and computer usually takes up space and requires several separate pieces of equipment.

In SOI, an STM32 Black Pill board modulates the laser and synchronously acquires the light, measured by an OPT101 photodiode with integrated transimpedance amplifier, and the sound, picked up by an INMP441 digital MEMS microphone. Lock-in detection is done in software, in Python, on both channels. The board also drives a mechanical chopper made from a computer fan, which allows modulation at higher frequencies.

In the video, SOI is introduced and a photoacoustic measurement is followed from start to finish on a stainless steel sample: the setup, the control interface, the frequency sweep, the calibration and the use of the mechanical chopper. The same platform allows optical and acoustic measurements, and opens the way to other photothermal techniques, optical spectroscopy and luminescence decay measurements. The results shown are preliminary and part of a paper in preparation.

**Further reading**

- [Code, firmware, documentation and examples](https://github.com/mbelancon/SOI) (GPL-3.0 license)
- [SOI on the instrumentation page](/#soi)
- Contact: marcosbelancon@utfpr.edu.br

Acknowledgments: CNPq (grants 304060/2023-2, Research Productivity Fellowship, and 402473/2023-0, Universal Project), CAPES, Finep, Fundação Araucária and UTFPR.

The video is in Portuguese; English subtitles are available on YouTube.

</div>
