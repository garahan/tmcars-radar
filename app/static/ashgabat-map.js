/* Real-GPS Digital 2D Tactical Map & Heatmap of Ashgabat (OpenStreetMap Vector Geometry) */

(function () {
  // True-scale cosine-corrected WGS84 projection for Ashgabat Metro (900 x 600, zero distortion!)
  // E-W: 34.23 km (58.135 -> 58.525 E), N-S: 22.60 km (37.865 -> 38.068 N) => 26.29 px / km
  const MAP_W = 900;
  const MAP_H = 600;
  const LON_MIN = 58.135;
  const LON_MAX = 58.525;
  const LAT_MIN = 37.865;
  const LAT_MAX = 38.068;
  const PX_PER_KM = 26.29;

  function project(lat, lon) {
    const x = ((lon - LON_MIN) / (LON_MAX - LON_MIN)) * MAP_W;
    const y = ((LAT_MAX - lat) / (LAT_MAX - LAT_MIN)) * MAP_H;
    return { x: +x.toFixed(1), y: +y.toFixed(1) };
  }

  function unproject(x, y) {
    const lon = LON_MIN + (x / MAP_W) * (LON_MAX - LON_MIN);
    const lat = LAT_MAX - (y / MAP_H) * (LAT_MAX - LAT_MIN);
    return { lat, lon };
  }

  // Real OpenStreetMap Ashgabat vector geometry (trunk highways, primary boulevards,
  // Arçabil elitka corridor, Karakum Canal, Trans-Caspian Railway, ASB Airport runways)
  const OSM_VECTORS = {"trunk": "M1225 595L1185 573L1080 510L1008 493L882 475 M810 452L807 460 M670 414L652 403 M518 305L499 286 M663 411L712 432 M511 199L594 264 M873 475L884 476 M628 118L691 133L705 141L716 153L744 194L788 225L798 236L805 249L809 270L805 286L794 317L793 334 M794 334L794 316 M882 475L861 471 M283 147L245 125 M285 148L298 156 M692 134L628 118 M794 339L794 334 M810 452L829 411L828 396L818 384 M784 343L763 342L753 343L736 358L726 362L715 360L706 355 M807 460L810 452 M796 353L790 346 M698 350L715 361L727 362L736 358L752 344L772 342 M816 381L801 368 M689 342L653 317L596 265 M793 339L794 356L799 366 M594 264L605 274 M238 121L252 129 M272 140L283 148 M298 156L347 180L416 223L469 260 M642 308L698 350 M579 635L595 632L609 625L642 598L659 579L664 562 M664 563L663 560L664 563 M662 563L660 577L642 598L607 626L593 632L579 634 M615 61L626 93L628 118 M884 476L1007 493L1082 511L1185 574L1225 595 M654 405L663 411 M732 440L772 448 M616 379L602 370 M614 282L642 308 M605 274L614 282 M637 394L648 401 M469 260L476 265 M541 328L533 320 M579 354L600 370 M481 269L476 264 M455 250L426 230 M476 265L481 269 M487 275L504 291 M801 368L795 358L794 339 M628 118L628 101L624 84 M799 366L823 389L829 403L826 418L810 452 M816 381L796 353 M602 372L621 383 M621 382L616 379 M518 305L532 320 M533 320L518 305 M615 378L614 376L612 377L613 379L615 378 M706 355L698 349 M790 346L784 343 M772 342L781 344L787 348L799 366 M596 265L515 201L477 177L426 136L414 118L368 66 M253 130L272 140 M245 125L233 118 M218 110L237 121 M233 118L216 108 M866 474L873 475 M859 471L865 474 M860 471L850 468 M844 466L859 471 M850 468L840 464 M832 463L844 466 M840 464L830 462 M801 456L814 462 M830 462L814 461 M772 448L731 439 M717 435L732 440 M731 439L704 429 M712 432L717 435 M704 429L688 421 M688 421L670 414 M648 401L654 405 M652 403L637 393 M628 388L637 394 M637 393L621 382 M621 383L628 388 M584 357L543 329 M574 351L579 354 M570 348L574 351 M558 340L570 348 M542 328L556 338 M532 320L542 328 M504 291L518 305 M498 286L488 275 M488 275L481 269 M481 269L487 275 M476 264L469 260 M469 260L455 250 M376 197L346 179 M346 179L303 158 M303 158L298 155 M772 448L801 456 M814 462L832 463 M814 461L795 453L772 448 M602 370L600 370L602 370 M400 212L376 197 M426 230L400 212 M601 369L584 357 M698 349L689 342 M368 66L412 117L427 137L477 177L511 199 M795 315L807 284L809 270L807 252L802 241L788 225L744 194L712 148L705 140L692 134 M298 155L285 148", "primary": "M552 334L558 326 M680 407L674 417 M561 558L557 558 M521 501L498 496L465 482 M464 483L497 497L517 500 M568 464L568 460 M564 505L563 509 M560 557L563 510 M499 532L542 557 M557 558L561 558 M558 564L557 572 M453 509L468 512 M588 280L591 280L591 277L588 278L588 280 M591 278L599 270 M586 474L586 481 M558 616L553 612 M557 614L558 585 M464 483L464 481L464 483 M271 508L349 509 M608 260L612 256 M612 256L608 260 M618 250L630 238L635 228L634 218L627 200 M608 260L600 268 M164 227L181 177L179 170L163 147 M270 508L271 528L280 537L460 596L542 605 M164 228L254 269 M200 307L249 277L255 270 M460 510L462 511L462 509L460 510 M557 620L557 614 M396 509L351 509 M546 557L533 553L505 535 M468 511L452 508 M547 558L557 558 M581 559L583 558L581 559 M663 560L613 560 M559 559L559 557L558 558L559 559 M580 558L572 558 M609 560L662 563 M520 501L542 505 M581 560L581 565 M477 267L449 305 M547 416L539 423L491 446L480 456 M546 415L541 409 M551 335L545 339 M626 200L634 218L634 228L630 237L618 250 M588 280L584 287 M674 417L667 428L666 436 M464 482L468 473L488 448L539 423L548 416 M463 483L462 499 M521 501L502 528 M582 555L585 511 M569 455L571 434 M568 455L568 459 M595 380L579 406 M565 496L568 465 M568 460L568 464 M538 461L550 442L557 422 M616 160L625 134L628 118 M616 175L626 200 M627 200L616 175 M616 175L616 160 M615 160L616 175 M664 290L620 249 M163 147L178 170L180 177L164 226 M580 406L584 395L595 379 M578 408L573 426 M547 417L557 423L567 425 M664 511L625 510 M681 408L686 393 M695 351L701 341 M543 506L548 508 M542 504L525 501 M558 572L558 564 M557 585L556 629 M580 580L580 621L577 633 M582 565L583 560 M555 614L559 618 M552 611L539 604L460 595L281 537L275 533L271 527L270 508 M351 509L396 510 M349 509L271 508 M654 320L662 305 M662 304L653 320 M662 305L664 294 M620 250L663 290 M521 501L531 486L533 470L538 462 M694 350L693 357 M557 422L549 443L538 461 M591 510L625 511 M578 633L581 621L581 580 M124 98L151 129 M163 147L151 129 M600 268L608 260 M599 269L590 277 M541 343L535 354L533 364 M620 249L613 258L610 255L619 247 M570 308L583 288 M613 378L607 387 M596 405L599 399 M646 330L634 348 M427 324L433 326 M615 376L619 370 M664 561L664 518L665 512 M542 344L552 336 M530 375L530 381 M530 382L531 375 M664 294L662 304 M530 381L540 409 M540 409L545 416 M541 409L530 382 M559 325L570 308 M643 441L618 441L588 431 M448 306L433 326 M449 306L478 267 M427 324L383 295L370 289L295 286L255 269 M578 510L563 509 M665 442L648 442 M666 510L666 496 M665 512L663 560 M693 364L686 393 M693 357L695 351 M686 393L680 407 M686 393L688 384 M587 464L586 438 M587 467L586 472 M590 424L591 419 M586 438L587 433 M587 432L586 441 M674 417L681 408 M666 448L666 460 M666 436L666 448 M666 436L667 429L674 417 M666 448L666 436 M462 506L464 483 M561 558L570 559 M570 558L561 558 M628 118L615 160 M666 460L666 448 M666 460L666 473 M666 473L665 477 M666 473L666 460 M666 481L666 473 M270 507L270 482L255 423L233 383L200 307 M199 308L234 385L256 427L269 480L270 507 M688 384L693 364 M607 387L614 378 M587 431L574 427 M588 432L620 441L647 442 M588 430L587 432L588 430 M600 398L606 389 M595 406L593 411 M590 419L589 424 M586 441L587 464 M606 388L600 397 M618 370L614 376 M624 362L628 357 M634 348L654 320 M628 357L624 362 M584 511L582 555 M549 509L563 510 M548 508L543 505 M585 500L584 506 M586 481L587 474 M587 473L587 467 M583 288L558 325 M584 287L589 281 M618 250L612 256 M612 256L618 250 M557 572L557 575 M542 605L553 612 M480 456L467 473L463 482 M470 513L473 515 M462 502L461 505 M589 424L588 430 M588 430L590 424 M151 129L163 147 M151 129L124 97 M653 320L647 329 M806 247L887 233L899 223L943 176 M809 265L806 249 M581 578L582 565 M581 565L580 578 M572 559L580 559 M693 364L693 357 M693 357L693 364 M567 467L564 505 M595 379L601 371 M600 371L595 380 M532 367L531 371 M666 496L666 484 M700 341L694 350 M665 484L665 491 M254 269L247 278L200 306 M254 269L164 227 M255 270L297 287L370 289L427 324 M434 326L448 306 M434 326L427 324 M571 434L572 429 M571 434L568 455 M572 427L557 422L548 416 M567 425L572 427 M574 428L586 432 M574 427L579 408 M532 367L535 355L540 346 M665 477L665 482 M665 491L665 510 M625 510L591 510 M625 511L664 511 M568 459L569 455 M563 509L549 508 M563 509L565 496 M563 510L578 510 M563 510L558 557 M632 351L634 348 M634 348L632 351 M628 357L631 353 M630 353L628 357 M622 365L624 362 M624 362L622 365 M621 367L618 370 M619 370L621 367 M592 413L591 418 M591 418L593 413 M586 481L586 489 M586 489L586 481 M585 492L585 500 M585 500L586 492 M578 510L583 510 M583 510L578 510 M591 510L586 510 M586 510L591 510 M544 340L541 343 M398 510L453 509 M452 508L398 509 M542 421L539 423 M557 558L547 557 M542 557L546 558 M500 532L519 504 M538 462L532 470L531 486L522 498 M525 501L521 501 M517 500L520 501 M558 585L558 580 M557 581L557 585 M553 612L555 614 M594 559L584 559 M613 560L608 559 M583 559L595 560 M604 560L609 560 M608 559L596 559 M599 560L604 560 M585 506L585 500 M572 429L571 434 M599 399L596 405 M593 411L596 406 M532 371L532 367 M806 249L801 239 M558 325L552 334 M647 442L665 442 M648 442L643 441 M488 524L497 530 M494 528L468 511 M473 515L486 523 M497 530L494 528", "archabil": "M797 537L796 546L791 556L785 561L776 564L669 561 M668 562L778 564L785 561L793 554L797 545L798 537 M798 532L798 507L802 475 M804 469L797 504 M669 561L664 561 M802 475L807 460 M807 460L804 469 M797 504L797 533", "canal": "M478 462L502 465L532 457L543 464L562 464L578 467L595 477L678 482L695 478 M779 338L782 334 M796 314L809 294L826 278L832 273L846 271L853 265L864 244L864 239 M795 420L802 419L807 415L821 422 M818 337L833 339L840 336L847 337L852 340 M492 126L484 119L476 123 M717 432L719 410L723 403L776 344 M935 339L879 330L850 333L833 332L810 337L722 338L692 336L682 329L609 257L528 204 M528 204L477 172L430 131 M430 131L370 63L276 4L257 -15L240 -20L211 -39 M422 455L474 462 M864 237L868 230L866 229L866 225L860 222L865 214L877 210L882 206L887 189L895 185L906 194L917 186L916 182L910 176L913 160L908 153L913 148L917 132 M782 334L793 315 M376 621L378 611L382 603L398 589 M423 597L408 593 M531 641L508 612L475 604L472 601L459 601L439 606 M438 606L428 603 M396 586L368 578L340 578L331 572 M331 571L318 554L275 539 M236 524L252 524 M338 589L338 584 M365 585L347 583L341 581 M253 523L257 522 M438 612L439 617 M437 606L437 611 M318 572L329 566 M589 194L588 186L584 182L582 165L592 154L595 125L606 100L590 30 M560 224L551 213L550 198L541 184 M541 184L535 176L525 170L518 163 M695 478L709 470L713 464L717 457L717 443 M717 443L717 435 M450 526L449 511 M448 507L448 475 M440 517L435 517 M422 517L417 517 M417 517L415 517L415 527 M349 530L398 529 M428 480L431 475 M398 527L397 508L401 484L425 483L426 481 M732 368L728 371L721 372L715 369L706 377L704 394L711 397 M737 363L732 368 M721 372L704 388 M764 342L742 367 M700 287L712 267L714 253L706 246L688 248 M714 316L716 312L711 306 M703 295L703 289L701 287 M705 299L703 295 M711 306L706 299 M783 332L734 331 M778 331L774 333L774 336 M803 335L810 334L835 317L837 299L833 287 M803 334L795 331 M828 322L819 318L803 334 M778 331L778 321L774 319L736 311L723 305L730 288 M782 221L741 272L752 275L750 283 M750 283L745 303L726 298 M815 191L804 196L783 220 M857 126L852 156L815 191 M586 202L590 198L589 195 M704 561L705 551L702 540L711 527L716 513L718 511L725 513L735 502L733 480L729 472L716 459 M664 621L676 596L700 576L703 565", "rail": "M72 -72L90 -68L285 48L320 60L329 65L358 104L363 116L361 135L345 156L346 170L354 181L380 196 M643 396L617 378 M2720 1514L2583 1418L2502 1406L2488 1399L2458 1374L2441 1354L2408 1335L2360 1300L2221 1172L2189 1154L2167 1130L2133 1111L2111 1085L1959 970L1571 794L1340 651L1305 612L1294 604L1267 590L1236 584L1220 576L1158 521L1144 512L914 476 M379 195L352 179L346 170L345 159L348 150L386 112 M638 392L614 376 M584 356L540 326L464 251L381 196 M610 374L584 356 M112 37L143 58 M386 112L396 102 M413 86L407 91 M406 92L402 96 M471 4L428 68L413 86 M856 464L821 457 M913 476L856 464 M818 457L740 440L717 433L662 409L611 375", "runway": "M550 280L463 231 M480 200L567 250", "water": ""};

  // Real WGS84 GPS coordinates for 58 Ashgabat districts & surrounding towns
  // Ground-truth audited via OpenStreetMap Nominatim (Dec 2026)
  // tier: 1 = always visible at Metro zoom, 2 = visible at Core City zoom (>=1.55), 3 = detail zoom (>=2.35)
  const RAW_NODES = [
    // === CENTRAL & 30 MKR (User's Priority Hunt Zone) ===
    { key: "30 mkr", labelRu: "30 мкр", zone: "Center", lat: 37.9556, lon: 58.3513, subCityId: "2497626275", tier: 1, favorite: true, targetZone: true },
    { key: "Kim raýon", labelRu: "Ким р-н", zone: "Center", lat: 37.9495, lon: 58.3660, subCityId: "2497626293", tier: 2, targetZone: true },
    { key: "Kemine", labelRu: "Кемине", zone: "Center", lat: 37.9445, lon: 58.3745, subCityId: "2497626279", tier: 3, targetZone: true },
    { key: "Türkmenbaşy", labelRu: "Туркменбаши", zone: "Center", lat: 37.9390, lon: 58.3820, subCityId: "2497626279", tier: 2, targetZone: true },
    { key: "Podwoýski", labelRu: "Подвойского", zone: "Center", lat: 37.9193, lon: 58.3534, subCityId: "2497626260", tier: 2, targetZone: true },
    { key: "Sowetskiý", labelRu: "Советская", zone: "Center", lat: 37.9268, lon: 58.3785, subCityId: "2497626286", tier: 2, targetZone: true },
    { key: "Aýtakow / Oguzhan", labelRu: "Айтакова", zone: "Center", lat: 37.9245, lon: 58.3855, subCityId: "2497626280", tier: 3, targetZone: true },
    { key: "Çehow / Nyýazow", labelRu: "Чехова", zone: "Center", lat: 37.9365, lon: 58.3935, subCityId: "3518041469", tier: 3, targetZone: true },
    { key: "Dosaaf", labelRu: "Досааф", zone: "Center", lat: 37.9142, lon: 58.3851, subCityId: "2497626292", tier: 3, targetZone: true },

    // === MIKRORAYONS 1 - 11 (Exact OSM Coordinates!) ===
    { key: "1 mkr", labelRu: "1 мкр", zone: "Center", lat: 37.9323, lon: 58.4032, subCityId: "2497626265", tier: 2, targetZone: true },
    { key: "2 mkr", labelRu: "2 мкр", zone: "Center", lat: 37.9272, lon: 58.4107, subCityId: "2497626266", tier: 3, targetZone: true },
    { key: "3 mkr", labelRu: "3 мкр", zone: "Center", lat: 37.9250, lon: 58.3932, subCityId: "2497626267", tier: 2, targetZone: true },
    { key: "4 mkr", labelRu: "4 мкр", zone: "Center", lat: 37.9224, lon: 58.4007, subCityId: "2497626268", tier: 2, targetZone: true },
    { key: "5 mkr", labelRu: "5 мкр", zone: "Center", lat: 37.9210, lon: 58.4100, subCityId: "2497626270", tier: 3, targetZone: true },
    { key: "6 mkr", labelRu: "6 мкр", zone: "Center", lat: 37.9218, lon: 58.4187, subCityId: "2497626269", tier: 2, targetZone: true },
    { key: "8 mkr", labelRu: "8 мкр", zone: "Center", lat: 37.9221, lon: 58.4321, subCityId: "2497626271", tier: 2, targetZone: true },
    { key: "9 mkr", labelRu: "9 мкр", zone: "Center", lat: 37.9147, lon: 58.4095, subCityId: "2497626272", tier: 3, targetZone: true },
    { key: "10 mkr", labelRu: "10 мкр", zone: "Center", lat: 37.9143, lon: 58.4175, subCityId: "2497626273", tier: 3, targetZone: true },
    { key: "11 mkr", labelRu: "11 мкр", zone: "Center", lat: 37.9141, lon: 58.4306, subCityId: "2497626274", tier: 1, targetZone: true },

    // === HOWDAN A / B / W (Exact OSM: North of Mir, West of 9 mkr) ===
    { key: "Howdan W", labelRu: "Гаудан В", zone: "South", lat: 37.9158, lon: 58.3936, subCityId: "2497626278", tier: 2 },
    { key: "Howdan A", labelRu: "Гаудан А", zone: "South", lat: 37.9164, lon: 58.4015, subCityId: "2497626276", tier: 3 },
    { key: "Howdan B", labelRu: "Гаудан Б", zone: "South", lat: 37.9121, lon: 58.4016, subCityId: "2497626277", tier: 3 },

    // === MIR (PARAHAT) 1 - 8 (Exact OSM Southeast Residential Belt — Priority Hunt Zone!) ===
    { key: "Mir 1 (Parahat 1)", labelRu: "Мир 1", zone: "East", lat: 37.9065, lon: 58.3844, subCityId: "2497626296", tier: 2, targetZone: true },
    { key: "Mir 2 (Parahat 2)", labelRu: "Мир 2", zone: "East", lat: 37.9008, lon: 58.3842, subCityId: "2497626297", tier: 2, targetZone: true },
    { key: "Mir 3 (Parahat 3)", labelRu: "Мир 3", zone: "East", lat: 37.9044, lon: 58.3941, subCityId: "2497626299", tier: 3, targetZone: true },
    { key: "Mir 4 (Parahat 4)", labelRu: "Мир 4", zone: "East", lat: 37.8988, lon: 58.3933, subCityId: "2497626300", tier: 1, targetZone: true },
    { key: "Mir 5 (Parahat 5)", labelRu: "Мир 5", zone: "East", lat: 37.9087, lon: 58.4017, subCityId: "2497626303", tier: 3, targetZone: true },
    { key: "Mir 6 (Parahat 6)", labelRu: "Мир 6", zone: "East", lat: 37.9087, lon: 58.3936, subCityId: "2497626301", tier: 3, targetZone: true },
    { key: "Mir 7 (Parahat 7)", labelRu: "Мир 7", zone: "East", lat: 37.8949, lon: 58.4119, subCityId: "2497626304", tier: 1, targetZone: true },
    { key: "Mir 8 (Parahat 8)", labelRu: "Мир 8", zone: "East", lat: 37.8920, lon: 58.4205, subCityId: "2497626305", tier: 2, targetZone: true },
    { key: "Moskowskiý", labelRu: "Московская", zone: "East", lat: 37.9095, lon: 58.3805, subCityId: "2497626283", tier: 3, targetZone: true },
    { key: "Nebitgaz", labelRu: "Нефтегаз", zone: "East", lat: 37.9040, lon: 58.3775, subCityId: "2497626284", tier: 2 },
    { key: "Berkarar", labelRu: "Беркарар", zone: "East", lat: 37.8940, lon: 58.3700, subCityId: "2497626310", tier: 1 },
    { key: "Bedew", labelRu: "Бедев", zone: "East", lat: 37.9402, lon: 58.4333, subCityId: "2497626259", tier: 2 },
    { key: "Köne Gämi", labelRu: "Кёне Гями", zone: "East", lat: 37.9104, lon: 58.4721, subCityId: "2497626304", tier: 1 },
    { key: "Änew", labelRu: "Аннау", zone: "East", lat: 37.8967, lon: 58.5027, subCityId: "57168", cityCode: "AH", tier: 1 },

    // === SOUTH & SOUTHWEST ELITKA CORRIDOR (13-16 tapgyr, Olimpiýa, Atatürk, Arçabil, Berzeňňi) ===
    { key: "16-njy tapgyr", labelRu: "16 этап", zone: "South", lat: 37.9606, lon: 58.3377, subCityId: "2868820848", tier: 2 },
    { key: "15-nji tapgyr", labelRu: "15 этап", zone: "South", lat: 37.9015, lon: 58.3485, subCityId: "2497626282", tier: 1 },
    { key: "14-nji tapgyr", labelRu: "14 этап", zone: "South", lat: 37.9220, lon: 58.3720, subCityId: "2497626281", tier: 2 },
    { key: "13-nji tapgyr", labelRu: "13 этап", zone: "South", lat: 37.9110, lon: 58.3560, subCityId: "3518042741", tier: 3 },
    { key: "Olimpiýa", labelRu: "Олимпийский", zone: "South", lat: 37.9045, lon: 58.3753, subCityId: "2497626285", tier: 1 },
    { key: "Atatürk", labelRu: "Ататурка", zone: "South", lat: 37.8935, lon: 58.3625, subCityId: "2497626253", tier: 3 },
    { key: "Arçabil", labelRu: "Арчабиль", zone: "South", lat: 37.8920, lon: 58.3290, subCityId: "2497626255", tier: 2 },
    { key: "Berzeňňi", labelRu: "Берзенги", zone: "South", lat: 37.8859, lon: 58.3711, subCityId: "2497626257", tier: 1 },

    // === NORTH & NORTHEAST (Airport, Çoganly, Hitrowka, Garadamak, Şor, Altyn Asyr, Täze zaman) ===
    { key: "Gagarin / Aeroport", labelRu: "Аэропорт", zone: "North", lat: 37.9869, lon: 58.3608, subCityId: "2497626306", tier: 1 },
    { key: "Hitrowka", labelRu: "Хитровка", zone: "North", lat: 37.9532, lon: 58.3946, subCityId: "2497626313", tier: 1 },
    { key: "Çoganly", labelRu: "Чоганлы", zone: "North", lat: 38.0036, lon: 58.4048, subCityId: "2497626312", tier: 1 },
    { key: "Garadamak", labelRu: "Гарадамак", zone: "North", lat: 37.9777, lon: 58.4326, subCityId: "2497626287", tier: 1 },
    { key: "Şor daça", labelRu: "Шор дача", zone: "North", lat: 37.9629, lon: 58.4365, subCityId: "2497626315", tier: 2 },
    { key: "Altyn Asyr (Jygyllyk)", labelRu: "Алтын Асыр", zone: "North", lat: 38.0464, lon: 58.4225, subCityId: "2497626254", tier: 2 },
    { key: "Täze zaman", labelRu: "Тязе заман", zone: "North", lat: 38.0615, lon: 58.2980, subCityId: "2497626309", tier: 1 },

    // === WEST & NORTHWEST (Köşi, Gurtly, Ruhabat, Ýalkym, Gökje, Bagyr, Bekrewe, Herrikgala, Gypjak, Büzmeýin) ===
    { key: "Köşi", labelRu: "Кёши", zone: "West", lat: 37.9644, lon: 58.3384, subCityId: "2497626295", tier: 1 },
    { key: "Gurtly", labelRu: "Гуртли", zone: "West", lat: 37.9882, lon: 58.3174, subCityId: "2497626291", tier: 1 },
    { key: "Ruhabat", labelRu: "Рухабат", zone: "West", lat: 37.9919, lon: 58.3232, subCityId: "2497626308", tier: 3 },
    { key: "Ýalkym", labelRu: "Ялкым", zone: "West", lat: 37.9868, lon: 58.2841, subCityId: "2497626316", tier: 1 },
    { key: "Gökje", labelRu: "Гёкдже", zone: "West", lat: 37.9820, lon: 58.2362, subCityId: "2497626289", tier: 1 },
    { key: "Bagyr", labelRu: "Багир", zone: "West", lat: 37.9711, lon: 58.2193, subCityId: "2497626256", tier: 1 },
    { key: "Bekrewe", labelRu: "Бекреве", zone: "West", lat: 37.9294, lon: 58.2938, subCityId: "2497626258", tier: 1 },
    { key: "Herrikgala", labelRu: "Херрикгала", zone: "West", lat: 38.0226, lon: 58.2296, subCityId: "2497626314", tier: 2 },
    { key: "Gypjak", labelRu: "Кипджак", zone: "West", lat: 38.0256, lon: 58.2641, subCityId: "2497626307", tier: 2 },
    { key: "Büzmeýin", labelRu: "Бузмеин", zone: "West", lat: 38.0548, lon: 58.1496, subCityId: "2497626261", tier: 1 },
    { key: "Arkadag", labelRu: "Аркадаг ↖", zone: "West", lat: 38.0600, lon: 58.1400, subCityId: null, cityCode: "ARKADAG", tier: 2 },
  ];

  const ASHGABAT_NODES = RAW_NODES.map((n) => {
    const p = project(n.lat, n.lon);
    return { ...n, x: p.x, y: p.y };
  });

  // Real Iconic Ashgabat Landmark Beacons (projected via verified OSM GPS!)
  const LANDMARKS = [
    { icon: "✈️", en: "ASB Airport", ru: "Аэропорт ASB", tm: "ASB Aeroporty", lat: 37.9869, lon: 58.3608 },
    { icon: "🏟️", en: "Olympic Complex", ru: "Олимп. городок", tm: "Olimpiýa şäherçesi", lat: 37.9045, lon: 58.3753 },
    { icon: "🛍️", en: "Berkarar Mall", ru: "ТРЦ Беркарар", tm: "Berkarar SDAM", lat: 37.8940, lon: 58.3700 },
    { icon: "🏛️", en: "Independence Mon.", ru: "Монумент Независ.", tm: "Garaşsyzlyk binasy", lat: 37.8812, lon: 58.3824 },
    { icon: "🎪", en: "Circus · 30 mkr", ru: "Цирк · 30 мкр", tm: "Sirk · 30 mkr", lat: 37.9544, lon: 58.3620 },
  ].map((lm) => ({ ...lm, ...project(lm.lat, lm.lon) }));

  // Real Avenue Labels at verified OSM coordinates
  const ROAD_LABELS = [
    { en: "Arçabil şaýoly", ru: "пр. Арчабиль", tm: "Arçabil şaýoly", lat: 37.893, lon: 58.285, rot: 14, color: "rgba(52,211,153,0.68)" },
    { en: "Karakum Canal", ru: "Каракумский канал", tm: "Garagum derýasy", lat: 37.994, lon: 58.435, rot: 12, color: "rgba(125,211,252,0.72)" },
    { en: "Magtymguly şaýoly", ru: "пр. Магтымгулы", tm: "Magtymguly şaýoly", lat: 37.947, lon: 58.376, rot: 18, color: "rgba(148,163,184,0.62)" },
    { en: "10 ýyl Abadançylyk", ru: "ул. Московская", tm: "10 ýyl Abadançylyk", lat: 37.903, lon: 58.404, rot: 0, color: "rgba(148,163,184,0.58)" },
    { en: "Aýlaw ýoly (Ring)", ru: "Объездная", tm: "Aýlaw ýoly", lat: 38.015, lon: 58.362, rot: -6, color: "rgba(148,163,184,0.52)" },
  ].map((rl) => ({ ...rl, ...project(rl.lat, rl.lon) }));

  // 1-Tap Tactical Camera Presets (smooth instant focus on real Ashgabat zones!)
  function presetCam(lat, lon, zoom) {
    const p = project(lat, lon);
    return { zoom, panX: MAP_W / 2 - p.x, panY: MAP_H / 2 - p.y };
  }

  const CAMERA_PRESETS = {
    core: presetCam(37.926, 58.385, 2.05),      // Core Ashgabat: 30 mkr, 1-11 mkr, Howdan, Mir 1-8, Olimpiýa
    mkr30: presetCam(37.954, 58.352, 2.95),     // Laser-focused on 30 mkr, Köşi, 15-16 tapgyr, Kim, Gurtly
    mir: presetCam(37.909, 58.405, 3.05),       // Mir 1-8, Howdan A/B/W, 1-11 mkr, Berkarar
    houses: presetCam(37.978, 58.325, 1.38),    // Çoganly, Garadamak, Gurtly, Ýalkym, Gökje, Bagyr, Bekrewe
    metro: { zoom: 1.0, panX: 0, panY: 0 },     // Full 34km Ashgabat Metro (Büzmeýin -> Änew)
  };

  const mapState = {
    mode: "heatmap",   // heatmap | tags | all
    metric: "ppm2",    // ppm2 | price | count
    preset: "core",
    selectedKey: null,
    zoom: CAMERA_PRESETS.core.zoom,
    panX: CAMERA_PRESETS.core.panX,
    panY: CAMERA_PRESETS.core.panY,
    dragging: false,
    dragMoved: false,
    dragStartX: 0,
    dragStartY: 0,
    dragOriginPanX: 0,
    dragOriginPanY: 0,
    pinchDist: 0,
    pinchZoomStart: 1,
    activePointers: new Map(),
  };

  function shortTagValue(stats, metric, currency) {
    if (!stats) return "";
    if (metric === "budget") {
      const pct = Number(stats.budget_40_55_pct || 0);
      return pct > 0 ? `${Math.round(pct)}%` : "0%";
    }
    if (metric === "count") return `${stats.count}`;
    if (metric === "price") {
      const v = currency === "TMT" ? stats.median_tmt : stats.median_usd;
      if (!v) return `${stats.count}`;
      if (currency === "TMT") return v >= 1_000_000 ? `${(v / 1_000_000).toFixed(1)}M` : `${Math.round(v / 1000)}k`;
      return v >= 1000 ? `$${Math.round(v / 1000)}k` : `$${v}`;
    }
    const p = currency === "TMT" ? stats.median_tmt_per_m2 : stats.median_usd_per_m2;
    if (p) return currency === "TMT" ? `${Math.round(p / 1000)}k/m²` : `$${Math.round(p)}`;
    const v = currency === "TMT" ? stats.median_tmt : stats.median_usd;
    if (v) return currency === "TMT" ? `${Math.round(v / 1000)}k` : `$${Math.round(v / 1000)}k`;
    return `${stats.count}`;
  }

  function heatColor(ratio, metric) {
    if (metric === "budget") {
      // Higher % in $40k-$55k = brighter emerald! 0% = muted slate
      if (ratio <= 0.01) return "#475569";
      if (ratio >= 0.55) return "#10b981";
      if (ratio >= 0.25) return "#34d399";
      return "#f59e0b";
    }
    if (metric === "count") {
      return ratio > 0.65 ? "#38bdf8" : ratio > 0.35 ? "#3b82f6" : "#6366f1";
    }
    // True market price gradient: Emerald (affordable) -> Amber (mid) -> Orange (upper) -> Red (premium elitka)
    if (ratio <= 0.28) return "#10b981";
    if (ratio <= 0.55) return "#f59e0b";
    if (ratio <= 0.78) return "#f97316";
    return "#ef4444";
  }

  function computeViewBox() {
    const vbW = MAP_W / mapState.zoom;
    const vbH = MAP_H / mapState.zoom;
    const maxPanX = (MAP_W - vbW) / 2 + 70;
    const maxPanY = (MAP_H - vbH) / 2 + 70;
    mapState.panX = Math.max(-maxPanX, Math.min(maxPanX, mapState.panX));
    mapState.panY = Math.max(-maxPanY, Math.min(maxPanY, mapState.panY));
    const vbX = (MAP_W - vbW) / 2 - mapState.panX;
    const vbY = (MAP_H - vbH) / 2 - mapState.panY;
    return { vbX, vbY, vbW, vbH };
  }

  function updateHudReadout() {
    const { vbX, vbY, vbW, vbH } = computeViewBox();
    const center = unproject(vbX + vbW / 2, vbY + vbH / 2);
    const gpsEl = document.getElementById("mapHudGps");
    if (gpsEl) {
      gpsEl.textContent = `${center.lat.toFixed(3)}°N · ${center.lon.toFixed(3)}°E · ${mapState.zoom.toFixed(1)}×`;
    }
    const scaleBar = document.getElementById("mapScaleBar");
    const scaleLbl = document.getElementById("mapScaleLabel");
    if (scaleBar && scaleLbl) {
      const svg = document.getElementById("ashgabatSvg");
      const pxPerUnit = svg ? svg.getBoundingClientRect().width / vbW : 0.8;
      const kmChoice = mapState.zoom >= 2.5 ? 1 : mapState.zoom >= 1.4 ? 2 : 5;
      const barPx = Math.max(28, Math.min(96, Math.round(kmChoice * PX_PER_KM * pxPerUnit)));
      scaleBar.style.width = `${barPx}px`;
      scaleLbl.textContent = `${kmChoice} km`;
    }
  }

  function renderAshgabatMap(opts) {
    const container = document.getElementById("ashgabatMapViewport");
    const inspector = document.getElementById("mapInspector");
    if (!container) return;

    const { districts = [], currency = "USD", lang = "en", fmtCurr } = opts;

    const statsByKey = new Map();
    for (const d of districts) statsByKey.set(d.district, d);

    const metricNum = (s) => {
      if (!s) return 0;
      if (mapState.metric === "budget") return Number(s.budget_40_55_pct || 0);
      if (mapState.metric === "count") return s.count || 0;
      if (mapState.metric === "price") return (currency === "TMT" ? s.median_tmt : s.median_usd) || 0;
      return (
        (currency === "TMT" ? s.median_tmt_per_m2 : s.median_usd_per_m2) ||
        (currency === "TMT" ? s.median_tmt : s.median_usd) ||
        0
      );
    };

    // Use robust P10 -> P90 percentile bounds so one outlier district never washes out the heatmap!
    const activeValues = ASHGABAT_NODES.map((n) => metricNum(statsByKey.get(n.key)))
      .filter((v) => v > 0)
      .sort((a, b) => a - b);
    const p10 = activeValues.length >= 6 ? activeValues[Math.floor(activeValues.length * 0.1)] : activeValues[0] || 0;
    const p90 = activeValues.length >= 6 ? activeValues[Math.floor(activeValues.length * 0.9)] : activeValues[activeValues.length - 1] || 1;
    const minVal = mapState.metric === "budget" ? 0 : p10;
    const maxVal = mapState.metric === "budget" ? Math.max(40, p90) : Math.max(p10 + 1, p90);
    const span = Math.max(1, maxVal - minVal);

    const { vbX, vbY, vbW, vbH } = computeViewBox();

    // Inverse-zoom scale keeps pins & labels crisp and readable at every zoom level (1.0x -> 4.2x)!
    const invS = +(1 / Math.pow(mapState.zoom, 0.72)).toFixed(3);
    const maxTier = mapState.mode === "all" ? 3 : mapState.zoom >= 2.35 ? 3 : mapState.zoom >= 1.55 ? 2 : 1;

    const heatBlobs = [];
    const pinNodes = [];

    for (const node of ASHGABAT_NODES) {
      const st = statsByKey.get(node.key);
      const val = metricNum(st);
      const hasData = Boolean(st && st.count > 0);
      const ratio =
        hasData && val > 0
          ? Math.max(0, Math.min(1, activeValues.length > 1 ? (val - minVal) / span : 0.35))
          : 0;
      const color = hasData ? heatColor(ratio, mapState.metric) : "#64748b";
      const isSelected = mapState.selectedKey === node.key;
      const dispName = lang === "ru" ? node.labelRu : node.key.split(" (")[0];

      if (hasData && (mapState.mode === "heatmap" || mapState.mode === "tags") && !(mapState.metric === "budget" && val <= 0)) {
        const weight = mapState.metric === "budget" ? Math.sqrt(val) * 3.5 : Math.sqrt(Math.min(st.count, 400)) * 2.2;
        const radius = Math.min(46, (17 + weight) * Math.max(0.72, invS));
        const opacity = mapState.mode === "heatmap" ? 0.56 : 0.24;
        heatBlobs.push(
          `<circle cx="${node.x}" cy="${node.y}" r="${radius.toFixed(1)}" fill="${color}" fill-opacity="${opacity}" filter="url(#heatBlur)" />`
        );
      }

      // When viewing full 58-district market, avoid overlapping pins at low zoom: show tier-filtered + favorite + selected!
      const showNode = isSelected || node.favorite || mapState.mode === "all" || node.tier <= maxTier;
      if (!showNode) continue;

      const showTag = hasData && (mapState.mode === "tags" || mapState.mode === "heatmap");
      const tagText = hasData ? shortTagValue(st, mapState.metric, currency) : "";
      const pillW = Math.max(44, tagText.length * 7.4 + 14);

      pinNodes.push(`
        <g class="map-node ${hasData ? "has-data" : "idle"} ${isSelected ? "selected" : ""}" data-district-key="${node.key.replaceAll('"', "&quot;")}" transform="translate(${node.x}, ${node.y}) scale(${invS})">
          ${node.favorite && !isSelected ? `<circle r="13" fill="none" stroke="rgba(250, 204, 21, 0.85)" stroke-width="1.6" stroke-dasharray="3 2" />` : ""}
          ${isSelected ? `<circle r="19" fill="none" stroke="#34d399" stroke-width="2.2" class="pulse-ring" />` : ""}
          ${
            showTag
              ? `
                <rect x="${-pillW / 2}" y="-25" width="${pillW}" height="19" rx="9.5" fill="rgba(7,11,18,0.94)" stroke="${isSelected ? "#34d399" : color}" stroke-width="${isSelected ? 2 : 1.4}" />
                <text x="0" y="-12.5" text-anchor="middle" fill="#f8fafc" font-size="9.5" font-weight="750" font-family="-apple-system,sans-serif">${tagText}</text>
                <circle r="${isSelected ? 5.5 : 4.2}" fill="${color}" stroke="#070b12" stroke-width="1.6" />
                <text x="0" y="13.5" text-anchor="middle" fill="#f1f5f9" font-size="8.8" font-weight="700" class="map-label-shadow">${dispName}</text>
              `
              : `
                <circle r="${isSelected ? 5 : node.favorite ? 4.4 : 2.9}" fill="${node.favorite ? "#facc15" : hasData ? color : "#64748b"}" stroke="#070b12" stroke-width="1.3" />
                <text x="0" y="11.5" text-anchor="middle" fill="${node.favorite ? "#fde047" : "#94a3b8"}" font-size="${node.tier === 1 || node.favorite ? 8.5 : 7.5}" font-weight="${node.tier === 1 || node.favorite ? 650 : 500}" class="map-label-shadow">${dispName}</text>
              `
          }
        </g>
      `);
    }

    // Subtle landmark pins (shown when zoomed in >= 1.5x so city feels instantly recognizable!)
    const landmarkNodes =
      mapState.zoom >= 1.45
        ? LANDMARKS.map(
            (lm) => `
            <g transform="translate(${lm.x}, ${lm.y}) scale(${invS})" pointer-events="none" opacity="0.72">
              <text x="0" y="0" text-anchor="middle" font-size="10">${lm.icon}</text>
              <text x="0" y="9.5" text-anchor="middle" fill="rgba(148,163,184,0.75)" font-size="6.8" font-weight="600" class="map-label-shadow">${lm[lang] || lm.en}</text>
            </g>`
          ).join("")
        : "";

    const roadLabelsSvg = ROAD_LABELS.map(
      (rl) => `
      <text x="${rl.x}" y="${rl.y}" fill="${rl.color}" font-size="${(7.5 * invS).toFixed(1)}" font-weight="650" letter-spacing="0.4"
            transform="rotate(${rl.rot} ${rl.x} ${rl.y})" pointer-events="none" class="map-label-shadow">${rl[lang] || rl.en}</text>`
    ).join("");

    const mtnLabel =
      lang === "ru"
        ? "▲  КЁПЕТДАГ  ·  KOPETDAG FOOTHILLS  ▲"
        : lang === "tm"
        ? "▲  KÖPETDAG ETEKLERI  ▲"
        : "▲  KOPETDAG MOUNTAIN FOOTHILLS  ▲";
    const roadStrokeScale = Math.max(0.45, invS);
    // Subtle convex polygon marking the user's Target Hunt Corridor (30 mkr -> Center -> 1-11 mkr -> Mir 1-8)
    const targetPolyPts = [
      [37.961, 58.344], [37.958, 58.374], [37.938, 58.414],
      [37.925, 58.438], [37.908, 58.436], [37.887, 58.426],
      [37.893, 58.378], [37.916, 58.347], [37.945, 58.344],
    ]
      .map(([la, lo]) => {
        const pt = project(la, lo);
        return `${pt.x},${pt.y}`;
      })
      .join(" ");
    const targetZoneLblPos = project(37.942, 58.352);
    const targetZoneLbl =
      lang === "ru"
        ? "🎯 ЦЕЛЕВАЯ ЗОНА (30 МКР · ЦЕНТР · МИР)"
        : lang === "tm"
        ? "🎯 MAKSAT ZOLAGY (30 MKR · MERKEZ · PARAHAT)"
        : "🎯 TARGET ZONE (30 MKR · CENTER · MIR)";

    container.innerHTML = `
      <svg id="ashgabatSvg" class="ashgabat-svg" viewBox="${vbX.toFixed(1)} ${vbY.toFixed(1)} ${vbW.toFixed(1)} ${vbH.toFixed(1)}" preserveAspectRatio="xMidYMid slice">
        <defs>
          <filter id="heatBlur" x="-70%" y="-70%" width="240%" height="240%">
            <feGaussianBlur stdDeviation="12" />
          </filter>
          <filter id="canalGlow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="2.2" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <linearGradient id="bgTerrainGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#070c15" />
            <stop offset="76%" stop-color="#0b1322" />
            <stop offset="100%" stop-color="#0e1a24" />
          </linearGradient>
          <linearGradient id="kopetdagGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="rgba(16,185,129,0.03)" />
            <stop offset="55%" stop-color="rgba(16,185,129,0.12)" />
            <stop offset="100%" stop-color="rgba(16,185,129,0.24)" />
          </linearGradient>
          <pattern id="tacGrid" width="26.29" height="26.29" patternUnits="userSpaceOnUse">
            <path d="M 26.29 0 L 0 0 0 26.29" fill="none" stroke="rgba(148,163,184,0.055)" stroke-width="0.6" />
          </pattern>
        </defs>

        <!-- Background + True 1km x 1km Tactical Coordinate Grid -->
        <rect x="-150" y="-150" width="1200" height="900" fill="url(#bgTerrainGrad)" />
        <rect x="-150" y="-150" width="1200" height="900" fill="url(#tacGrid)" />

        <!-- Kopetdag Southern Topographic Foothill Contours (Real South Orientation) -->
        <path d="M -80 548 Q 160 515 390 540 Q 620 562 980 546 L 980 700 L -80 700 Z" fill="url(#kopetdagGrad)" />
        <path d="M -80 554 Q 160 524 390 548 Q 620 570 980 554" fill="none" stroke="rgba(16,185,129,0.22)" stroke-width="1" stroke-dasharray="4 3" />
        <path d="M -80 572 Q 180 546 410 566 Q 640 584 980 570" fill="none" stroke="rgba(16,185,129,0.3)" stroke-width="1.2" />
        <text x="480" y="588" text-anchor="middle" fill="rgba(52,211,153,0.48)" font-size="9" font-weight="700" letter-spacing="2.8">${mtnLabel}</text>

        <!-- Real OpenStreetMap Primary Ashgabat Boulevards -->
        <path d="${OSM_VECTORS.primary}" fill="none" stroke="rgba(148,163,184,0.26)" stroke-width="${(1.35 * roadStrokeScale).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round" />

        <!-- Real OpenStreetMap Trunk Highways & Ring Road (Aýlaw ýoly, M37, Türkmenbaşy) -->
        <path d="${OSM_VECTORS.trunk}" fill="none" stroke="rgba(148,163,184,0.46)" stroke-width="${(2.05 * roadStrokeScale).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round" />

        <!-- Real Arçabil / Çandybil / Köpetdag South Elitka Corridor -->
        <path d="${OSM_VECTORS.archabil}" fill="none" stroke="rgba(16,185,129,0.52)" stroke-width="${(2.3 * roadStrokeScale).toFixed(2)}" stroke-linecap="round" stroke-linejoin="round" />

        <!-- Real Trans-Caspian Railway Line -->
        <path d="${OSM_VECTORS.rail}" fill="none" stroke="rgba(251,191,36,0.28)" stroke-width="${(1.5 * roadStrokeScale).toFixed(2)}" />
        <path d="${OSM_VECTORS.rail}" fill="none" stroke="rgba(251,191,36,0.55)" stroke-width="${(1.1 * roadStrokeScale).toFixed(2)}" stroke-dasharray="4 4" />

        <!-- Real Karakum Canal (Glowing Cyan Waterway) -->
        <path d="${OSM_VECTORS.canal}" fill="none" stroke="rgba(56,189,248,0.42)" stroke-width="${(3.8 * roadStrokeScale).toFixed(2)}" stroke-linecap="round" filter="url(#canalGlow)" />
        <path d="${OSM_VECTORS.canal}" fill="none" stroke="rgba(186,230,253,0.75)" stroke-width="${(1.1 * roadStrokeScale).toFixed(2)}" stroke-linecap="round" />

        <!-- Real Ashgabat International Airport Twin Runways -->
        <path d="${OSM_VECTORS.runway}" fill="none" stroke="rgba(226,232,240,0.85)" stroke-width="${(2.6 * roadStrokeScale).toFixed(2)}" stroke-linecap="square" />

        <!-- Subtle Avenue Labels -->
        <g class="map-road-labels">${roadLabelsSvg}</g>

        <!-- Iconic Landmarks -->
        <g class="map-landmarks">${landmarkNodes}</g>

        <!-- User Target Hunt Corridor (30 mkr · Center · Mir 1-8) -->
        <polygon points="${targetPolyPts}" fill="rgba(16,185,129,0.045)" stroke="rgba(52,211,153,0.42)" stroke-width="${(1.3 * roadStrokeScale).toFixed(2)}" stroke-dasharray="5 4" pointer-events="none" />
        <text x="${targetZoneLblPos.x}" y="${targetZoneLblPos.y}" fill="rgba(52,211,153,0.72)" font-size="${(6.8 * invS).toFixed(1)}" font-weight="700" letter-spacing="0.5" pointer-events="none" class="map-label-shadow">${targetZoneLbl}</text>

        <!-- Live Price/Demand Heatmap Layer -->
        <g class="map-heat-layer">${heatBlobs.join("")}</g>

        <!-- District Pins & Live Price Tags -->
        <g class="map-pins-layer">${pinNodes.join("")}</g>
      </svg>
    `;

    // Sync camera preset pill states
    document.querySelectorAll("#mapCameraPresets .map-cam-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.cam === mapState.preset);
    });

    updateHudReadout();

    // Tap/click handlers on district pins
    container.querySelectorAll(".map-node").forEach((g) => {
      g.addEventListener("click", (e) => {
        e.stopPropagation();
        if (mapState.dragMoved) return;
        const key = g.dataset.districtKey;
        mapState.selectedKey = mapState.selectedKey === key ? null : key;
        renderAshgabatMap(opts);
      });
    });

    // Smooth Pan + 2-Finger Pinch-to-Zoom + Desktop Wheel Zoom + Double-Tap Zoom!
    const svg = document.getElementById("ashgabatSvg");
    if (svg) {
      let lastTap = 0;
      let rafId = 0;
      let wheelTimer = 0;

      const applyLiveViewBox = () => {
        if (rafId) return;
        rafId = requestAnimationFrame(() => {
          rafId = 0;
          const vb = computeViewBox();
          svg.setAttribute("viewBox", `${vb.vbX.toFixed(1)} ${vb.vbY.toFixed(1)} ${vb.vbW.toFixed(1)} ${vb.vbH.toFixed(1)}`);
          updateHudReadout();
        });
      };

      svg.onpointerdown = (e) => {
        if (e.target.closest(".map-node")) return;
        svg.setPointerCapture?.(e.pointerId);
        mapState.activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

        if (mapState.activePointers.size === 2) {
          const pts = Array.from(mapState.activePointers.values());
          mapState.pinchDist = Math.hypot(pts[1].x - pts[0].x, pts[1].y - pts[0].y);
          mapState.pinchZoomStart = mapState.zoom;
          mapState.dragging = false;
          return;
        }

        // Double-tap to zoom in smoothly on mobile/desktop
        const now = Date.now();
        if (now - lastTap < 280) {
          lastTap = 0;
          mapState.preset = "";
          mapState.zoom = Math.min(4.2, +(mapState.zoom + 0.75).toFixed(2));
          renderAshgabatMap(opts);
          return;
        }
        lastTap = now;

        mapState.dragging = true;
        mapState.dragMoved = false;
        mapState.dragStartX = e.clientX;
        mapState.dragStartY = e.clientY;
        mapState.dragOriginPanX = mapState.panX;
        mapState.dragOriginPanY = mapState.panY;
      };

      svg.onpointermove = (e) => {
        if (!mapState.activePointers.has(e.pointerId)) return;
        mapState.activePointers.set(e.pointerId, { x: e.clientX, y: e.clientY });

        if (mapState.activePointers.size === 2 && mapState.pinchDist > 10) {
          const pts = Array.from(mapState.activePointers.values());
          const dist = Math.hypot(pts[1].x - pts[0].x, pts[1].y - pts[0].y);
          const ratio = dist / mapState.pinchDist;
          mapState.zoom = Math.max(1.0, Math.min(4.2, +(mapState.pinchZoomStart * ratio).toFixed(2)));
          mapState.preset = "";
          applyLiveViewBox();
          return;
        }

        if (!mapState.dragging) return;
        const dx = e.clientX - mapState.dragStartX;
        const dy = e.clientY - mapState.dragStartY;
        if (Math.hypot(dx, dy) > 4) mapState.dragMoved = true;
        const rect = svg.getBoundingClientRect();
        const vb = computeViewBox();
        const scaleX = vb.vbW / Math.max(1, rect.width);
        const scaleY = vb.vbH / Math.max(1, rect.height);
        mapState.panX = mapState.dragOriginPanX + dx * scaleX;
        mapState.panY = mapState.dragOriginPanY + dy * scaleY;
        mapState.preset = "";
        applyLiveViewBox();
      };

      const endPtr = (e) => {
        const wasPinch = mapState.activePointers.size === 2;
        mapState.activePointers.delete(e.pointerId);
        if (wasPinch && mapState.activePointers.size < 2) {
          mapState.pinchDist = 0;
          renderAshgabatMap(opts);
        }
        if (mapState.activePointers.size === 0) {
          mapState.dragging = false;
        }
      };

      svg.onpointerup = endPtr;
      svg.onpointercancel = endPtr;

      svg.onwheel = (e) => {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 0.35 : -0.35;
        mapState.preset = "";
        mapState.zoom = Math.max(1.0, Math.min(4.2, +(mapState.zoom + delta).toFixed(2)));
        applyLiveViewBox();
        clearTimeout(wheelTimer);
        wheelTimer = setTimeout(() => renderAshgabatMap(opts), 160);
      };
    }

    // District Intel Inspector Card
    if (inspector) {
      if (!mapState.selectedKey) {
        inspector.classList.add("hidden");
      } else {
        const node = ASHGABAT_NODES.find((n) => n.key === mapState.selectedKey);
        const st = statsByKey.get(mapState.selectedKey);
        if (!node) {
          inspector.classList.add("hidden");
          return;
        }
        inspector.classList.remove("hidden");
        const title =
          lang === "ru"
            ? `${node.labelRu} (${node.key.split(" (")[0]})`
            : lang === "tm"
            ? node.key
            : `${node.key} · ${node.labelRu}`;
        const medPrice = st ? fmtCurr(st.median_usd, st.median_tmt) : "—";
        const medPpm2 = st && st.median_usd_per_m2 ? fmtCurr(st.median_usd_per_m2, st.median_tmt_per_m2, "/m²") : "—";
        const rangeLo = st && (st.p25_usd || st.min_usd);
        const rangeHi = st && (st.p75_usd || st.max_usd);
        const rangeStr = rangeLo && rangeHi ? `$${Math.round(rangeLo / 1000)}k – $${Math.round(rangeHi / 1000)}k` : "—";
        const adsCount = st ? st.count : 0;
        const budgetPct = st && st.budget_40_55_pct !== undefined ? `${st.budget_40_55_pct}%` : null;
        const roomEntries = st && st.median_by_rooms ? Object.entries(st.median_by_rooms) : [];
        const rmUnit = lang === "ru" ? "к" : lang === "tm" ? "ot" : "r";
        const roomsLine = roomEntries.length
          ? roomEntries.map(([rk, rv]) => `${rk === "4" ? "4+" : rk}${rmUnit}: <b>$${Math.round(rv / 1000)}k</b>`).join(" · ")
          : "";
        const trend = st && st.trend ? st.trend : "stable";
        const chgPct = st && st.price_change_pct !== null && st.price_change_pct !== undefined ? st.price_change_pct : null;
        const trendLabel =
          chgPct !== null
            ? `${chgPct > 0 ? "↗ +" : chgPct < 0 ? "↘ " : "→ "}${chgPct}%`
            : trend === "cooling"
            ? (lang === "ru" ? "↘ Охлаждение" : lang === "tm" ? "↘ Arzanlaýar" : "↘ Cooling")
            : trend === "heating"
            ? (lang === "ru" ? "↗ Рост" : lang === "tm" ? "↗ Gymmatlaýar" : "↗ Heating")
            : (lang === "ru" ? "→ Стабильно" : lang === "tm" ? "→ Durnukly" : "→ Stable");
        const liq = st && st.liquidity ? st.liquidity : "medium";
        const liqLabel =
          liq === "high"
            ? (lang === "ru" ? "⚡ Высокая ликвидность" : lang === "tm" ? "⚡ Ýokary likwidlik" : "⚡ High liquidity")
            : liq === "slow"
            ? (lang === "ru" ? "🐢 Медленный рынок" : lang === "tm" ? "🐢 Haýal bazar" : "🐢 Slow market")
            : (lang === "ru" ? "⚖️ Средняя ликвидность" : lang === "tm" ? "⚖️ Orta likwidlik" : "⚖️ Medium liquidity");
        const ownersLbl = lang === "ru" ? "Хозяева" : lang === "tm" ? "Eýeleri" : "Owners";
        const dayUnit = lang === "ru" ? "д" : lang === "tm" ? "g" : "d";
        const extraMeta = [
          budgetPct !== null ? `🎯 $40k–$55k: <b style="color:#34d399">${budgetPct}</b>` : "",
          st && st.owner_pct ? `👤 ${ownersLbl}: ${st.owner_pct}%` : "",
          st && st.avg_days_on_market ? `⏳ ~${st.avg_days_on_market}${dayUnit}` : "",
          `<span class="trend-pill trend-${trend}">${trendLabel}</span>`,
          `<span class="liq-pill liq-${liq}">${liqLabel}</span>`,
        ].filter(Boolean).join(" · ");
        const watchBtnLabel =
          lang === "ru" ? "📡 Следить за районом" : lang === "tm" ? "📡 Etraby yzarla" : "📡 Watch This District";
        const viewBtnLabel =
          lang === "ru" ? "🏠 В ленте" : lang === "tm" ? "🏠 Lentada gör" : "🏠 In Feed";
        const zoneLbl = lang === "ru" ? "Зона" : lang === "tm" ? "Zolak" : "Zone";
        const medPpm2Lbl = lang === "ru" ? "Медиана /м²" : lang === "tm" ? "Ortaça /m²" : "Median /m²";
        const medPriceLbl = lang === "ru" ? "Медиана цены" : lang === "tm" ? "Ortaça baha" : "Median Price";
        const typLbl = lang === "ru" ? "Типично (P25–P75)" : lang === "tm" ? "Adaty (P25–P75)" : "Typical (P25–P75)";

        inspector.innerHTML = `
          <div class="map-insp-top">
            <div>
              <div class="map-insp-title">📍 ${title}</div>
              <div class="muted small">${zoneLbl}: <strong>${node.zone}</strong> · <code>${node.lat.toFixed(4)}°N, ${node.lon.toFixed(4)}°E</code></div>
            </div>
            <button type="button" class="icon-btn" id="btnCloseMapInsp" aria-label="Close">✕</button>
          </div>
          <div class="map-insp-stats">
            <div class="stat-box">
              <div class="stat-val" style="color:#34d399">${medPpm2}</div>
              <div class="stat-lbl">${medPpm2Lbl}</div>
            </div>
            <div class="stat-box">
              <div class="stat-val">${medPrice}</div>
              <div class="stat-lbl">${medPriceLbl}</div>
            </div>
            <div class="stat-box">
              <div class="stat-val">${rangeStr}</div>
              <div class="stat-lbl">${typLbl} · ${adsCount}</div>
            </div>
          </div>
          ${extraMeta ? `<div class="small" style="margin-bottom:6px;color:#cbd5e1;line-height:1.6">${extraMeta}</div>` : ""}
          ${roomsLine ? `<div class="small muted" style="margin-bottom:8px">🚪 ${roomsLine}</div>` : ""}
          <div id="mapInspHistorySlot" class="map-insp-history"></div>
          <div class="map-insp-actions">
            ${adsCount > 0 ? `<button type="button" class="btn btn-secondary btn-sm" onclick="openDistrictInFeed('${node.key.replaceAll("'", "\\'")}')">${viewBtnLabel}</button>` : ""}
            <button type="button" class="btn btn-primary btn-sm" onclick="watchDistrictFromMap('${node.key.replaceAll("'", "\\'")}', '${node.labelRu.replaceAll("'", "\\'")}', '${node.subCityId || ""}', '${node.cityCode || "AG"}')">${watchBtnLabel}</button>
          </div>
        `;
        if (typeof window.loadDistrictInspectorHistory === "function") {
          window.loadDistrictInspectorHistory(node.key);
        }
        const closeBtn = document.getElementById("btnCloseMapInsp");
        if (closeBtn) {
          closeBtn.onclick = () => {
            mapState.selectedKey = null;
            renderAshgabatMap(opts);
          };
        }
      }
    }
  }

  window.AshgabatMap = {
    nodes: ASHGABAT_NODES,
    state: mapState,
    render: renderAshgabatMap,
    setMode(mode, opts) {
      mapState.mode = mode;
      renderAshgabatMap(opts);
    },
    setMetric(metric, opts) {
      mapState.metric = metric;
      renderAshgabatMap(opts);
    },
    focusPreset(presetKey, opts) {
      const cam = CAMERA_PRESETS[presetKey];
      if (!cam) return;
      mapState.preset = presetKey;
      mapState.zoom = cam.zoom;
      mapState.panX = cam.panX;
      mapState.panY = cam.panY;
      renderAshgabatMap(opts);
    },
    zoomBy(delta, opts) {
      mapState.preset = "";
      mapState.zoom = Math.max(1.0, Math.min(4.2, +(mapState.zoom + delta).toFixed(2)));
      if (mapState.zoom <= 1.01) {
        mapState.panX = 0;
        mapState.panY = 0;
      }
      renderAshgabatMap(opts);
    },
    resetView(opts) {
      this.focusPreset("core", opts);
    },
  };
})();
