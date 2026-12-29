'use strict';
const $=id=>document.getElementById(id);
const artwork={"AT_001":"AT_001.webp","AT_002":"AT_002.webp","AT_004":"AT_004.webp","AT_005":"AT_005.webp","AT_005t":"AT_005t.webp","AT_009":"AT_009.webp","AT_011":"AT_011.webp","AT_012":"AT_012.webp","AT_018":"AT_018.webp","AT_027":"AT_027.webp","AT_028":"AT_028.webp","AT_029":"AT_029.webp","AT_036":"AT_036.webp","AT_036t":"AT_036t.webp","AT_037":"AT_037.webp","AT_037a":"AT_037a.webp","AT_037b":"AT_037b.webp","AT_037t":"AT_037t.webp","AT_043":"AT_043.webp","AT_044":"AT_044.webp","AT_045":"AT_045.webp","AT_048":"AT_048.webp","AT_049":"AT_049.webp","AT_051":"AT_051.webp","AT_054":"AT_054.webp","AT_059":"AT_059.webp","AT_060":"AT_060.webp","AT_063":"AT_063.webp","AT_063t":"AT_063t.webp","AT_066":"AT_066.webp","AT_070":"AT_070.webp","AT_072":"AT_072.webp","AT_073":"AT_073.webp","AT_081":"AT_081.webp","AT_082":"AT_082.webp","AT_090":"AT_090.webp","AT_096":"AT_096.webp","AT_097":"AT_097.webp","AT_101":"AT_101.webp","AT_105":"AT_105.webp","AT_113":"AT_113.webp","AT_119":"AT_119.webp","AT_120":"AT_120.webp","AT_122":"AT_122.webp","AT_123":"AT_123.webp","AT_124":"AT_124.webp","AT_125":"AT_125.webp","AT_127":"AT_127.webp","AT_128":"AT_128.webp","AT_129":"AT_129.webp","AT_131":"AT_131.webp","AT_132":"AT_132.webp","AT_132_ROGUEt":"AT_132_ROGUEt.webp","AT_133":"AT_133.webp","AV_100":"AV_100.webp","AV_114":"AV_114.webp","AV_116":"AV_116.webp","AV_121":"AV_121.webp","AV_128":"AV_128.webp","AV_129":"AV_129.webp","AV_131":"AV_131.webp","AV_135":"AV_135.webp","AV_137":"AV_137.webp","AV_138":"AV_138.webp","AV_141t":"AV_141t.webp","AV_142t":"AV_142t.webp","AV_143":"AV_143.webp","AV_145":"AV_145.webp","AV_212":"AV_212.webp","AV_215":"AV_215.webp","AV_218":"AV_218.webp","AV_218t":"AV_218t.webp","AV_223":"AV_223.webp","AV_226":"AV_226.webp","AV_257":"AV_257.webp","AV_257t":"AV_257t.webp","AV_267":"AV_267.webp","AV_282":"AV_282.webp","AV_282t":"AV_282t.webp","AV_282t2":"AV_282t2.webp","AV_282t3":"AV_282t3.webp","AV_282t4":"AV_282t4.webp","AV_282t5":"AV_282t5.webp","AV_283":"AV_283.webp","AV_284":"AV_284.webp","AV_290":"AV_290.webp","AV_308":"AV_308.webp","AV_328":"AV_328.webp","AV_331":"AV_331.webp","AV_333":"AV_333.webp","AV_337t":"AV_337t.webp","AV_344":"AV_344.webp","AV_345":"AV_345.webp","AV_400":"AV_400.webp","BAR_020":"BAR_020.webp","BAR_021":"BAR_021.webp","BAR_024":"BAR_024.webp","BAR_025":"BAR_025.webp","BAR_031":"BAR_031.webp","BAR_035t":"BAR_035t.webp","BAR_038":"BAR_038.webp","BAR_044":"BAR_044.webp","BAR_044t":"BAR_044t.webp","BAR_044t2":"BAR_044t2.webp","BAR_048":"BAR_048.webp","BAR_072":"BAR_072.webp","BAR_072t":"BAR_072t.webp","BAR_073":"BAR_073.webp","BAR_074":"BAR_074.webp","BAR_075":"BAR_075.webp","BAR_076":"BAR_076.webp","BAR_076t":"BAR_076t.webp","BAR_077":"BAR_077.webp","BAR_077t":"BAR_077t.webp","BAR_078":"BAR_078.webp","BAR_080":"BAR_080.webp","BAR_305":"BAR_305.webp","BAR_305t":"BAR_305t.webp","BAR_305t2":"BAR_305t2.webp","BAR_306":"BAR_306.webp","BAR_310":"BAR_310.webp","BAR_313":"BAR_313.webp","BAR_318":"BAR_318.webp","BAR_321":"BAR_321.webp","BAR_324":"BAR_324.webp","BAR_329":"BAR_329.webp","BAR_333":"BAR_333.webp","BAR_334":"BAR_334.webp","BAR_533":"BAR_533.webp","BAR_533t":"BAR_533t.webp","BAR_536":"BAR_536.webp","BAR_536t":"BAR_536t.webp","BAR_536t2":"BAR_536t2.webp","BAR_539":"BAR_539.webp","BAR_540":"BAR_540.webp","BAR_541":"BAR_541.webp","BAR_542":"BAR_542.webp","BAR_546":"BAR_546.webp","BAR_547":"BAR_547.webp","BAR_549":"BAR_549.webp","BAR_550":"BAR_550.webp","BAR_550t":"BAR_550t.webp","BAR_551":"BAR_551.webp","BAR_552":"BAR_552.webp","BAR_720":"BAR_720.webp","BAR_721":"BAR_721.webp","BAR_721t":"BAR_721t.webp","BAR_721t2":"BAR_721t2.webp","BAR_735":"BAR_735.webp","BAR_748":"BAR_748.webp","BAR_751":"BAR_751.webp","BAR_751t":"BAR_751t.webp","BAR_812":"BAR_812.webp","BAR_843":"BAR_843.webp","BAR_846":"BAR_846.webp","BAR_847":"BAR_847.webp","BAR_854":"BAR_854.webp","BAR_860":"BAR_860.webp","BAR_873":"BAR_873.webp","BAR_878t":"BAR_878t.webp","BAR_896":"BAR_896.webp","BAR_902":"BAR_902.webp","BAR_918":"BAR_918.webp","BE_000":"BE_000.webp","BE_002":"BE_002.webp","BE_004":"BE_004.webp","BE_005":"BE_005.webp","BE_008":"BE_008.webp","BE_009":"BE_009.webp","BE_009t1":"BE_009t1.webp","BE_009t2":"BE_009t2.webp","BE_009t3":"BE_009t3.webp","BE_009t4":"BE_009t4.webp","BE_012":"BE_012.webp","BE_013":"BE_013.webp","BE_013t1":"BE_013t1.webp","BE_013t2":"BE_013t2.webp","BE_013t3":"BE_013t3.webp","BE_013t4":"BE_013t4.webp","BE_013t5":"BE_013t5.webp","BE_014":"BE_014.webp","BE_017":"BE_017.webp","BE_017t3":"BE_017t3.webp","BE_017t4":"BE_017t4.webp","BE_017t5":"BE_017t5.webp","BE_017t6":"BE_017t6.webp","BE_036":"BE_036.webp","BE_042":"BE_042.webp","BE_044":"BE_044.webp","BE_045":"BE_045.webp","BE_055":"BE_055.webp","BE_055t":"BE_055t.webp","BE_071":"BE_071.webp","BE_085":"BE_085.webp","BE_085t":"BE_085t.webp","BE_086":"BE_086.webp","BE_087":"BE_087.webp","BE_087t":"BE_087t.webp","BE_090":"BE_090.webp","BE_090t1":"BE_090t1.webp","BE_090t2":"BE_090t2.webp","BE_090t3":"BE_090t3.webp","BE_093":"BE_093.webp","BE_094":"BE_094.webp","BE_114":"BE_114.webp","BE_142":"BE_142.webp","BE_142t":"BE_142t.webp","BE_143":"BE_143.webp","BE_146":"BE_146.webp","BE_150":"BE_150.webp","BE_151":"BE_151.webp","BE_152":"BE_152.webp","BE_152t":"BE_152t.webp","BE_153":"BE_153.webp","BE_153t":"BE_153t.webp","BE_154":"BE_154.webp","BE_169":"BE_169.webp","BE_171":"BE_171.webp","BE_183":"BE_183.webp","BE_193":"BE_193.webp","BE_196":"BE_196.webp","BE_201":"BE_201.webp","BE_204":"BE_204.webp","BE_207":"BE_207.webp","BE_208":"BE_208.webp","BE_209":"BE_209.webp","BE_220":"BE_220.webp","BE_221":"BE_221.webp","BE_222":"BE_222.webp","BE_222t":"BE_222t.webp","BE_223":"BE_223.webp","BE_227":"BE_227.webp","BE_228":"BE_228.webp","BE_229":"BE_229.webp","BE_230":"BE_230.webp","BE_250":"BE_250.webp","BE_250t":"BE_250t.webp","BE_250t2":"BE_250t2.webp","BE_251":"BE_251.webp","BE_252":"BE_252.webp","BE_254":"BE_254.webp","BE_255":"BE_255.webp","BE_256":"BE_256.webp","BE_257":"BE_257.webp","BE_258":"BE_258.webp","BE_259":"BE_259.webp","BE_262":"BE_262.webp","BE_264":"BE_264.webp","BE_265":"BE_265.webp","BE_270":"BE_270.webp","BE_283":"BE_283.webp","BE_284":"BE_284.webp","BE_285":"BE_285.webp","BE_287":"BE_287.webp","BE_298":"BE_298.webp","BE_302":"BE_302.webp","BE_303":"BE_303.webp","BE_325":"BE_325.webp","BE_327":"BE_327.webp","BE_327t":"BE_327t.webp","BE_327t1":"BE_327t1.webp","BE_327t2":"BE_327t2.webp","BE_327t3":"BE_327t3.webp","BE_337":"BE_337.webp","BE_349":"BE_349.webp","BE_349t":"BE_349t.webp","BE_541":"BE_541.webp","BE_550":"BE_550.webp","BE_552":"BE_552.webp","BE_553":"BE_553.webp","BE_553t":"BE_553t.webp","BE_554":"BE_554.webp","BE_555":"BE_555.webp","BE_557":"BE_557.webp","BE_558":"BE_558.webp","BE_559":"BE_559.webp","BE_560":"BE_560.webp","BE_561":"BE_561.webp","BE_561t":"BE_561t.webp","BE_564":"BE_564.webp","BE_565":"BE_565.webp","BE_566":"BE_566.webp","BE_571":"BE_571.webp","BE_572":"BE_572.webp","BE_588":"BE_588.webp","BE_600":"BE_600.webp","BE_701":"BE_701.webp","BE_702":"BE_702.webp","BE_703":"BE_703.webp","BE_720":"BE_720.webp","BE_720t1":"BE_720t1.webp","BE_720t10":"BE_720t10.webp","BE_720t11":"BE_720t11.webp","BE_720t2":"BE_720t2.webp","BE_720t3":"BE_720t3.webp","BE_720t4":"BE_720t4.webp","BE_720t5":"BE_720t5.webp","BE_720t6":"BE_720t6.webp","BE_720t7":"BE_720t7.webp","BE_720t8":"BE_720t8.webp","BE_720t9":"BE_720t9.webp","BE_721":"BE_721.webp","BE_722":"BE_722.webp","BE_723":"BE_723.webp","BE_724":"BE_724.webp","BE_725":"BE_725.webp","BE_726":"BE_726.webp","BE_728":"BE_728.webp","BE_729":"BE_729.webp","BE_730":"BE_730.webp","BE_730t":"BE_730t.webp","BE_731":"BE_731.webp","BE_732":"BE_732.webp","BE_733":"BE_733.webp","BE_734":"BE_734.webp","BE_740":"BE_740.webp","BE_749":"BE_749.webp","BE_771":"BE_771.webp","BE_778":"BE_778.webp","BE_780":"BE_780.webp","BE_781":"BE_781.webp","BE_781t1":"BE_781t1.webp","BE_781t10":"BE_781t10.webp","BE_781t11":"BE_781t11.webp","BE_781t12":"BE_781t12.webp","BE_781t13":"BE_781t13.webp","BE_781t14":"BE_781t14.webp","BE_781t15":"BE_781t15.webp","BE_781t16":"BE_781t16.webp","BE_781t17":"BE_781t17.webp","BE_781t18":"BE_781t18.webp","BE_781t19":"BE_781t19.webp","BE_781t2":"BE_781t2.webp","BE_781t3":"BE_781t3.webp","BE_781t4":"BE_781t4.webp","BE_781t5":"BE_781t5.webp","BE_781t6":"BE_781t6.webp","BE_781t7":"BE_781t7.webp","BE_781t8":"BE_781t8.webp","BE_781t9":"BE_781t9.webp","BE_784":"BE_784.webp","BE_784t1":"BE_784t1.webp","BE_784t2":"BE_784t2.webp","BE_784t3":"BE_784t3.webp","BE_784t4":"BE_784t4.webp","BE_790":"BE_790.webp","BE_801":"BE_801.webp","BE_802":"BE_802.webp","BE_802t":"BE_802t.webp","BE_842":"BE_842.webp","BE_850":"BE_850.webp","BE_850t":"BE_850t.webp","BE_851":"BE_851.webp","BE_852":"BE_852.webp","BE_854":"BE_854.webp","BE_855":"BE_855.webp","BE_856":"BE_856.webp","BE_859":"BE_859.webp","BE_861":"BE_861.webp","BE_870":"BE_870.webp","BE_873":"BE_873.webp","BE_873t":"BE_873t.webp","BE_877":"BE_877.webp","BE_900":"BE_900.webp","BE_993":"BE_993.webp","BE_994":"BE_994.webp","BE_996":"BE_996.webp","BE_997":"BE_997.webp","BE_998":"BE_998.webp","BE_999":"BE_999.webp","BE_EVENT_100":"BE_EVENT_100.webp","BE_EVENT_101":"BE_EVENT_101.webp","BE_EVENT_102":"BE_EVENT_102.webp","BOT_020":"BOT_020.webp","BOT_031":"BOT_031.webp","BOT_034":"BOT_034.webp","BOT_035":"BOT_035.webp","BOT_050":"BOT_050.webp","BOT_054":"BOT_054.webp","BOT_059":"BOT_059.webp","BOT_066":"BOT_066.webp","BOT_066t":"BOT_066t.webp","BOT_079":"BOT_079.webp","BOT_093":"BOT_093.webp","BOT_101":"BOT_101.webp","BOT_102t":"BOT_102t.webp","BOT_103":"BOT_103.webp","BOT_107":"BOT_107.webp","BOT_236":"BOT_236.webp","BOT_243":"BOT_243.webp","BOT_245":"BOT_245.webp","BOT_246":"BOT_246.webp","BOT_251":"BOT_251.webp","BOT_254":"BOT_254.webp","BOT_257":"BOT_257.webp","BOT_258":"BOT_258.webp","BOT_270":"BOT_270.webp","BOT_270t":"BOT_270t.webp","BOT_283":"BOT_283.webp","BOT_312t":"BOT_312t.webp","BOT_404":"BOT_404.webp","BOT_411":"BOT_411.webp","BOT_420":"BOT_420.webp","BOT_424":"BOT_424.webp","BOT_433":"BOT_433.webp","BOT_434":"BOT_434.webp","BOT_444":"BOT_444.webp","BOT_445":"BOT_445.webp","BOT_445t":"BOT_445t.webp","BOT_447":"BOT_447.webp","BOT_451":"BOT_451.webp","BOT_453":"BOT_453.webp","BOT_511t":"BOT_511t.webp","BOT_536":"BOT_536.webp","BOT_537":"BOT_537.webp","BOT_537t":"BOT_537t.webp","BOT_540":"BOT_540.webp","BOT_548":"BOT_548.webp","BOT_555":"BOT_555.webp","BOT_558":"BOT_558.webp","BOT_563":"BOT_563.webp","BOT_573":"BOT_573.webp","BOT_576":"BOT_576.webp","BOT_600":"BOT_600.webp","BOT_700":"BOT_700.webp","BOT_906":"BOT_906.webp","BOT_908":"BOT_908.webp","BOT_910":"BOT_910.webp","BOT_911":"BOT_911.webp","BRM_003":"BRM_003.webp","BRM_004":"BRM_004.webp","BRM_019":"BRM_019.webp","BRM_022":"BRM_022.webp","BRM_022t":"BRM_022t.webp","BRM_025":"BRM_025.webp","BRM_027":"BRM_027.webp","BRM_027h":"BRM_027h.webp","BRM_027p":"BRM_027p.webp","BRM_028":"BRM_028.webp","BRM_029":"BRM_029.webp","BRM_030":"BRM_030.webp","BRM_030t":"BRM_030t.webp","BRM_031":"BRM_031.webp","BRM_034":"BRM_034.webp","BT_002":"BT_002.webp","BT_003":"BT_003.webp","BT_004":"BT_004.webp","BT_006":"BT_006.webp","BT_009":"BT_009.webp","BT_009t":"BT_009t.webp","BT_014":"BT_014.webp","BT_019":"BT_019.webp","BT_019t":"BT_019t.webp","BT_020":"BT_020.webp","BT_021":"BT_021.webp","BT_025":"BT_025.webp","BT_028":"BT_028.webp","BT_028t":"BT_028t.webp","BT_042":"BT_042.webp","BT_072":"BT_072.webp","BT_100":"BT_100.webp","BT_101":"BT_101.webp","BT_109":"BT_109.webp","BT_109t":"BT_109t.webp","BT_110":"BT_110.webp","BT_114":"BT_114.webp","BT_121":"BT_121.webp","BT_123":"BT_123.webp","BT_123t":"BT_123t.webp","BT_126":"BT_126.webp","BT_128":"BT_128.webp","BT_129":"BT_129.webp","BT_130":"BT_130.webp","BT_131":"BT_131.webp","BT_132":"BT_132.webp","BT_136":"BT_136.webp","BT_136t":"BT_136t.webp","BT_136ta":"BT_136ta.webp","BT_136tb":"BT_136tb.webp","BT_136tt":"BT_136tt.webp","BT_136tt2":"BT_136tt2.webp","BT_136tt3":"BT_136tt3.webp","BT_142":"BT_142.webp","BT_155":"BT_155.webp","BT_155t":"BT_155t.webp","BT_156":"BT_156.webp","BT_187":"BT_187.webp","BT_188":"BT_188.webp","BT_196":"BT_196.webp","BT_197":"BT_197.webp","BT_197t":"BT_197t.webp","BT_201":"BT_201.webp","BT_202":"BT_202.webp","BT_203":"BT_203.webp","BT_210":"BT_210.webp","BT_210t":"BT_210t.webp","BT_214":"BT_214.webp","BT_249":"BT_249.webp","BT_255":"BT_255.webp","BT_258":"BT_258.webp","BT_291":"BT_291.webp","BT_309":"BT_309.webp","BT_309t":"BT_309t.webp","BT_334":"BT_334.webp","BT_351":"BT_351.webp","BT_407":"BT_407.webp","BT_407t":"BT_407t.webp","BT_480":"BT_480.webp","BT_490":"BT_490.webp","BT_491":"BT_491.webp","BT_493":"BT_493.webp","BT_495":"BT_495.webp","BT_510":"BT_510.webp","BT_701":"BT_701.webp","BT_707":"BT_707.webp","BT_707t":"BT_707t.webp","BT_709":"BT_709.webp","BT_711":"BT_711.webp","BT_713":"BT_713.webp","BT_713t":"BT_713t.webp","BT_720":"BT_720.webp","BT_722":"BT_722.webp","BT_723":"BT_723.webp","BT_724":"BT_724.webp","BT_727":"BT_727.webp","BT_731":"BT_731.webp","BT_733":"BT_733.webp","BT_735":"BT_735.webp","BT_735t":"BT_735t.webp","BT_737":"BT_737.webp","BT_934":"BT_934.webp","BT_937":"BT_937.webp","CAP_000":"CAP_000.webp","CAP_001":"CAP_001.webp","CAP_002":"CAP_002.webp","CAP_003":"CAP_003.webp","CAP_004":"CAP_004.webp","CAP_005":"CAP_005.webp","CAP_006":"CAP_006.webp","CAP_101":"CAP_101.webp","CAP_102":"CAP_102.webp","CAP_103":"CAP_103.webp","CAP_104":"CAP_104.webp","CAP_105":"CAP_105.webp","CAP_106":"CAP_106.webp","CAP_107":"CAP_107.webp","CAP_107t":"CAP_107t.webp","CAP_400":"CAP_400.webp","CAP_400t2t":"CAP_400t2t.webp","CAP_401":"CAP_401.webp","CAP_402":"CAP_402.webp","CAP_403":"CAP_403.webp","CAP_404":"CAP_404.webp","CAP_405":"CAP_405.webp","CAP_405t1":"CAP_405t1.webp","CAP_405t2":"CAP_405t2.webp","CAP_405t3":"CAP_405t3.webp","CAP_405t4":"CAP_405t4.webp","CAP_405t5":"CAP_405t5.webp","CAP_405t6":"CAP_405t6.webp","CAP_405t7":"CAP_405t7.webp","CAP_405t8":"CAP_405t8.webp","CAP_405t9":"CAP_405t9.webp","CAP_405tb1":"CAP_405tb1.webp","CAP_405tb1b":"CAP_405tb1b.webp","CAP_405tb2":"CAP_405tb2.webp","CAP_405tb2b":"CAP_405tb2b.webp","CAP_405tb3":"CAP_405tb3.webp","CAP_405tb3b":"CAP_405tb3b.webp","CAP_406":"CAP_406.webp","CAP_407":"CAP_407.webp","CAP_800":"CAP_800.webp","CAP_801":"CAP_801.webp","CAP_802":"CAP_802.webp","CAP_802t":"CAP_802t.webp","CAP_803":"CAP_803.webp","CAP_804":"CAP_804.webp","CAP_805":"CAP_805.webp","CAP_805t":"CAP_805t.webp","CAP_806":"CAP_806.webp","CATA_111":"CATA_111.webp","CATA_130":"CATA_130.webp","CATA_131":"CATA_131.webp","CATA_132":"CATA_132.webp","CATA_132t":"CATA_132t.webp","CATA_133":"CATA_133.webp","CATA_134":"CATA_134.webp","CATA_134t":"CATA_134t.webp","CATA_134t2":"CATA_134t2.webp","CATA_134t3":"CATA_134t3.webp","CATA_135":"CATA_135.webp","CATA_135t":"CATA_135t.webp","CATA_136":"CATA_136.webp","CATA_138":"CATA_138.webp","CATA_139":"CATA_139.webp","CATA_139t":"CATA_139t.webp","CATA_139t2":"CATA_139t2.webp","CATA_139t3":"CATA_139t3.webp","CATA_139t4":"CATA_139t4.webp","CATA_140":"CATA_140.webp","CATA_150":"CATA_150.webp","CATA_150t":"CATA_150t.webp","CATA_150t1":"CATA_150t1.webp","CATA_151":"CATA_151.webp","CATA_151t":"CATA_151t.webp","CATA_151t1":"CATA_151t1.webp","CATA_153":"CATA_153.webp","CATA_153t":"CATA_153t.webp","CATA_153t1":"CATA_153t1.webp","CATA_154":"CATA_154.webp","CATA_154t":"CATA_154t.webp","CATA_154t1":"CATA_154t1.webp","CATA_155":"CATA_155.webp","CATA_155t":"CATA_155t.webp","CATA_155t1":"CATA_155t1.webp","CATA_156":"CATA_156.webp","CATA_158":"CATA_158.webp","CATA_158t":"CATA_158t.webp","CATA_160":"CATA_160.webp","CATA_161":"CATA_161.webp","CATA_180":"CATA_180.webp","CATA_185":"CATA_185.webp","CATA_186":"CATA_186.webp","CATA_186t":"CATA_186t.webp","CATA_190h":"CATA_190h.webp","CATA_190p":"CATA_190p.webp","CATA_190t10":"CATA_190t10.webp","CATA_190t11":"CATA_190t11.webp","CATA_190t12":"CATA_190t12.webp","CATA_190t13":"CATA_190t13.webp","CATA_190t14":"CATA_190t14.webp","CATA_200":"CATA_200.webp","CATA_201":"CATA_201.webp","CATA_202":"CATA_202.webp","CATA_203":"CATA_203.webp","CATA_206":"CATA_206.webp","CATA_208":"CATA_208.webp","CATA_209":"CATA_209.webp","CATA_210":"CATA_210.webp","CATA_210t":"CATA_210t.webp","CATA_213":"CATA_213.webp","CATA_215":"CATA_215.webp","CATA_216":"CATA_216.webp","CATA_300":"CATA_300.webp","CATA_300t1":"CATA_300t1.webp","CATA_300t2":"CATA_300t2.webp","CATA_300t3":"CATA_300t3.webp","CATA_301":"CATA_301.webp","CATA_302":"CATA_302.webp","CATA_303":"CATA_303.webp","CATA_304":"CATA_304.webp","CATA_305":"CATA_305.webp","CATA_306":"CATA_306.webp","CATA_306t1":"CATA_306t1.webp","CATA_306t2":"CATA_306t2.webp","CATA_307":"CATA_307.webp","CATA_308":"CATA_308.webp","CATA_432":"CATA_432.webp","CATA_432t1":"CATA_432t1.webp","CATA_432t2":"CATA_432t2.webp","CATA_432t3":"CATA_432t3.webp","CATA_432t4":"CATA_432t4.webp","CATA_452":"CATA_452.webp","CATA_452t":"CATA_452t.webp","CATA_458":"CATA_458.webp","CATA_464":"CATA_464.webp","CATA_464t":"CATA_464t.webp","CATA_465":"CATA_465.webp","CATA_465t":"CATA_465t.webp","CATA_467":"CATA_467.webp","CATA_469":"CATA_469.webp","CATA_470":"CATA_470.webp","CATA_470t1":"CATA_470t1.webp","CATA_471":"CATA_471.webp","CATA_472":"CATA_472.webp","CATA_473":"CATA_473.webp","CATA_474":"CATA_474.webp","CATA_475":"CATA_475.webp","CATA_476":"CATA_476.webp","CATA_476t":"CATA_476t.webp","CATA_477":"CATA_477.webp","CATA_478":"CATA_478.webp","CATA_478t":"CATA_478t.webp","CATA_479":"CATA_479.webp","CATA_479t":"CATA_479t.webp","CATA_479t2":"CATA_479t2.webp","CATA_479t3":"CATA_479t3.webp","CATA_480":"CATA_480.webp","CATA_481":"CATA_481.webp","CATA_483":"CATA_483.webp","CATA_484":"CATA_484.webp","CATA_485":"CATA_485.webp","CATA_487":"CATA_487.webp","CATA_488":"CATA_488.webp","CATA_488t":"CATA_488t.webp","CATA_488t2":"CATA_488t2.webp","CATA_489":"CATA_489.webp","CATA_489t":"CATA_489t.webp","CATA_489t2":"CATA_489t2.webp","CATA_490":"CATA_490.webp","CATA_491":"CATA_491.webp","CATA_492":"CATA_492.webp","CATA_493":"CATA_493.webp","CATA_494":"CATA_494.webp","CATA_496":"CATA_496.webp","CATA_497":"CATA_497.webp","CATA_498":"CATA_498.webp","CATA_499":"CATA_499.webp","CATA_525":"CATA_525.webp","CATA_525t":"CATA_525t.webp","CATA_526":"CATA_526.webp","CATA_527":"CATA_527.webp","CATA_527t2":"CATA_527t2.webp","CATA_528":"CATA_528.webp","CATA_528t":"CATA_528t.webp","CATA_529":"CATA_529.webp","CATA_530":"CATA_530.webp","CATA_533":"CATA_533.webp","CATA_550":"CATA_550.webp","CATA_550t":"CATA_550t.webp","CATA_550t2":"CATA_550t2.webp","CATA_550t3":"CATA_550t3.webp","CATA_550t4":"CATA_550t4.webp","CATA_550t5":"CATA_550t5.webp","CATA_550t6":"CATA_550t6.webp","CATA_551":"CATA_551.webp","CATA_551t":"CATA_551t.webp","CATA_552":"CATA_552.webp","CATA_552t":"CATA_552t.webp","CATA_553":"CATA_553.webp","CATA_553t":"CATA_553t.webp","CATA_554":"CATA_554.webp","CATA_556":"CATA_556.webp","CATA_557":"CATA_557.webp","CATA_558":"CATA_558.webp","CATA_560":"CATA_560.webp","CATA_561":"CATA_561.webp","CATA_561t":"CATA_561t.webp","CATA_563":"CATA_563.webp","CATA_564":"CATA_564.webp","CATA_565":"CATA_565.webp","CATA_565t":"CATA_565t.webp","CATA_566":"CATA_566.webp","CATA_567":"CATA_567.webp","CATA_568":"CATA_568.webp","CATA_569":"CATA_569.webp","CATA_570":"CATA_570.webp","CATA_580":"CATA_580.webp","CATA_580t":"CATA_580t.webp","CATA_581":"CATA_581.webp","CATA_582":"CATA_582.webp","CATA_584":"CATA_584.webp","CATA_585":"CATA_585.webp","CATA_586":"CATA_586.webp","CATA_591":"CATA_591.webp","CATA_610":"CATA_610.webp","CATA_612":"CATA_612.webp","CATA_613":"CATA_613.webp","CATA_614":"CATA_614.webp","CATA_615":"CATA_615.webp","CATA_615t":"CATA_615t.webp","CATA_616":"CATA_616.webp","CATA_621":"CATA_621.webp","CATA_697":"CATA_697.webp","CATA_699":"CATA_699.webp","CATA_720":"CATA_720.webp","CATA_721":"CATA_721.webp","CATA_722":"CATA_722.webp","CATA_723":"CATA_723.webp","CATA_724":"CATA_724.webp","CATA_725":"CATA_725.webp","CATA_725t":"CATA_725t.webp","CATA_726":"CATA_726.webp","CATA_726t":"CATA_726t.webp","CATA_726t1":"CATA_726t1.webp","CATA_780":"CATA_780.webp","CATA_780t":"CATA_780t.webp","CATA_785":"CATA_785.webp","CATA_786":"CATA_786.webp","CATA_820":"CATA_820.webp","CATA_820t":"CATA_820t.webp","CATA_820t2":"CATA_820t2.webp","CATA_897":"CATA_897.webp","CATA_898":"CATA_898.webp","CATA_978":"CATA_978.webp","CATA_979":"CATA_979.webp","CATA_999":"CATA_999.webp","CATA_EVENT_000":"CATA_EVENT_000.webp","CATA_EVENT_001":"CATA_EVENT_001.webp","CATA_EVENT_002":"CATA_EVENT_002.webp","CATA_EVENT_110":"CATA_EVENT_110.webp","CATA_EVENT_110t2":"CATA_EVENT_110t2.webp","CATA_EVENT_110t3":"CATA_EVENT_110t3.webp","CATA_EVENT_110t4":"CATA_EVENT_110t4.webp","CATA_EVENT_110t5":"CATA_EVENT_110t5.webp","CATA_EVENT_110t6":"CATA_EVENT_110t6.webp","CATA_EVENT_110t6t":"CATA_EVENT_110t6t.webp","CATA_EVENT_110t7":"CATA_EVENT_110t7.webp","CATA_EVENT_400":"CATA_EVENT_400.webp","CATA_EVENT_401":"CATA_EVENT_401.webp","CATA_EVENT_402":"CATA_EVENT_402.webp","CFM_020":"CFM_020.webp","CFM_021":"CFM_021.webp","CFM_026":"CFM_026.webp","CFM_060":"CFM_060.webp","CFM_065":"CFM_065.webp","CFM_066":"CFM_066.webp","CFM_095":"CFM_095.webp","CFM_120":"CFM_120.webp","CFM_308":"CFM_308.webp","CFM_308a":"CFM_308a.webp","CFM_308b":"CFM_308b.webp","CFM_315":"CFM_315.webp","CFM_315t":"CFM_315t.webp","CFM_324":"CFM_324.webp","CFM_324t":"CFM_324t.webp","CFM_325":"CFM_325.webp","CFM_333":"CFM_333.webp","CFM_335":"CFM_335.webp","CFM_341":"CFM_341.webp","CFM_344":"CFM_344.webp","CFM_620":"CFM_620.webp","CFM_621_m4":"CFM_621_m4.webp","CFM_621t10":"CFM_621t10.webp","CFM_621t2":"CFM_621t2.webp","CFM_621t3":"CFM_621t3.webp","CFM_621t37":"CFM_621t37.webp","CFM_621t4":"CFM_621t4.webp","CFM_621t5":"CFM_621t5.webp","CFM_621t6":"CFM_621t6.webp","CFM_621t8":"CFM_621t8.webp","CFM_621t9":"CFM_621t9.webp","CFM_623":"CFM_623.webp","CFM_637":"CFM_637.webp","CFM_643":"CFM_643.webp","CFM_650":"CFM_650.webp","CFM_657":"CFM_657.webp","CFM_666":"CFM_666.webp","CFM_667":"CFM_667.webp","CFM_668":"CFM_668.webp","CFM_669":"CFM_669.webp","CFM_670":"CFM_670.webp","CFM_671":"CFM_671.webp","CFM_672":"CFM_672.webp","CFM_685":"CFM_685.webp","CFM_687":"CFM_687.webp","CFM_688":"CFM_688.webp","CFM_691":"CFM_691.webp","CFM_696":"CFM_696.webp","CFM_707":"CFM_707.webp","CFM_712_t01":"CFM_712_t01.webp","CFM_712_t04":"CFM_712_t04.webp","CFM_712_t07":"CFM_712_t07.webp","CFM_712_t20":"CFM_712_t20.webp","CFM_713":"CFM_713.webp","CFM_750":"CFM_750.webp","CFM_756":"CFM_756.webp","CFM_759":"CFM_759.webp","CFM_781":"CFM_781.webp","CFM_800":"CFM_800.webp","CFM_806":"CFM_806.webp","CFM_807":"CFM_807.webp","CFM_808":"CFM_808.webp","CFM_811":"CFM_811.webp","CFM_815":"CFM_815.webp","CFM_902":"CFM_902.webp","CORE_AT_037":"CORE_AT_037.webp","CORE_AT_052":"CORE_AT_052.webp","CORE_AT_055":"CORE_AT_055.webp","CORE_AT_062":"CORE_AT_062.webp","CORE_AT_064":"CORE_AT_064.webp","CORE_AT_092":"CORE_AT_092.webp","CORE_AT_123":"CORE_AT_123.webp","CORE_AV_107":"CORE_AV_107.webp","CORE_AV_337":"CORE_AV_337.webp","CORE_BAR_310":"CORE_BAR_310.webp","CORE_BAR_311":"CORE_BAR_311.webp","CORE_BAR_313":"CORE_BAR_313.webp","CORE_BAR_541":"CORE_BAR_541.webp","CORE_BAR_801":"CORE_BAR_801.webp","CORE_BAR_812":"CORE_BAR_812.webp","CORE_BAR_878":"CORE_BAR_878.webp","CORE_BOT_222":"CORE_BOT_222.webp","CORE_BOT_256":"CORE_BOT_256.webp","CORE_BOT_451":"CORE_BOT_451.webp","CORE_BOT_576":"CORE_BOT_576.webp","CORE_BRM_013":"CORE_BRM_013.webp","CORE_BT_035":"CORE_BT_035.webp","CORE_BT_072":"CORE_BT_072.webp","CORE_BT_120":"CORE_BT_120.webp","CORE_BT_156":"CORE_BT_156.webp","CORE_BT_187":"CORE_BT_187.webp","CORE_BT_201":"CORE_BT_201.webp","CORE_BT_235":"CORE_BT_235.webp","CORE_BT_292":"CORE_BT_292.webp","CORE_BT_321":"CORE_BT_321.webp","CORE_BT_351":"CORE_BT_351.webp","CORE_BT_416":"CORE_BT_416.webp","CORE_BT_423":"CORE_BT_423.webp","CORE_BT_480":"CORE_BT_480.webp","CORE_BT_491":"CORE_BT_491.webp","CORE_BT_493":"CORE_BT_493.webp","CORE_BT_510":"CORE_BT_510.webp","CORE_BT_701":"CORE_BT_701.webp","CORE_BT_781":"CORE_BT_781.webp","CORE_BT_801":"CORE_BT_801.webp","CORE_BT_921":"CORE_BT_921.webp","CORE_CATA_001":"CORE_CATA_001.webp","CORE_CATA_002":"CORE_CATA_002.webp","CORE_CATA_004":"CORE_CATA_004.webp","CORE_CATA_006":"CORE_CATA_006.webp","CORE_CATA_007":"CORE_CATA_007.webp","CORE_CATA_009":"CORE_CATA_009.webp","CORE_CFM_120":"CORE_CFM_120.webp","CORE_CFM_344":"CORE_CFM_344.webp","CORE_CFM_604":"CORE_CFM_604.webp","CORE_CFM_670":"CORE_CFM_670.webp","CORE_CFM_751":"CORE_CFM_751.webp","CORE_CFM_753":"CORE_CFM_753.webp","CORE_CFM_781":"CORE_CFM_781.webp","CORE_CFM_790":"CORE_CFM_790.webp","CORE_CS1_112":"CORE_CS1_112.webp","CORE_CS1_130":"CORE_CS1_130.webp","CORE_CS2_004":"CORE_CS2_004.webp","CORE_CS2_009":"CORE_CS2_009.webp","CORE_CS2_023":"CORE_CS2_023.webp","CORE_CS2_024":"CORE_CS2_024.webp","CORE_CS2_028":"CORE_CS2_028.webp","CORE_CS2_029":"CORE_CS2_029.webp","CORE_CS2_032":"CORE_CS2_032.webp","CORE_CS2_042":"CORE_CS2_042.webp","CORE_CS2_053":"CORE_CS2_053.webp","CORE_CS2_062":"CORE_CS2_062.webp","CORE_CS2_064":"CORE_CS2_064.webp","CORE_CS2_065":"CORE_CS2_065.webp","CORE_CS2_072":"CORE_CS2_072.webp","CORE_CS2_074":"CORE_CS2_074.webp","CORE_CS2_075":"CORE_CS2_075.webp","CORE_CS2_076":"CORE_CS2_076.webp","CORE_CS2_088":"CORE_CS2_088.webp","CORE_CS2_089":"CORE_CS2_089.webp","CORE_CS2_093":"CORE_CS2_093.webp","CORE_CS2_094":"CORE_CS2_094.webp","CORE_CS2_108":"CORE_CS2_108.webp","CORE_CS2_117":"CORE_CS2_117.webp","CORE_CS2_120":"CORE_CS2_120.webp","CORE_CS2_122":"CORE_CS2_122.webp","CORE_CS2_179":"CORE_CS2_179.webp","CORE_CS2_181":"CORE_CS2_181.webp","CORE_CS2_182":"CORE_CS2_182.webp","CORE_CS2_188":"CORE_CS2_188.webp","CORE_CS2_189":"CORE_CS2_189.webp","CORE_CS2_222":"CORE_CS2_222.webp","CORE_CS2_231":"CORE_CS2_231.webp","CORE_CS3_030":"CORE_CS3_030.webp","CORE_DAL_575":"CORE_DAL_575.webp","CORE_DAL_720":"CORE_DAL_720.webp","CORE_DMF_067":"CORE_DMF_067.webp","CORE_DMF_511":"CORE_DMF_511.webp","CORE_DRG_024":"CORE_DRG_024.webp","CORE_DRG_079":"CORE_DRG_079.webp","CORE_DRG_107":"CORE_DRG_107.webp","CORE_DRG_226":"CORE_DRG_226.webp","CORE_DRG_256":"CORE_DRG_256.webp","CORE_DRG_403":"CORE_DRG_403.webp","CORE_DS1_184":"CORE_DS1_184.webp","CORE_DS1_185":"CORE_DS1_185.webp","CORE_EDR_001":"CORE_EDR_001.webp","CORE_EDR_002":"CORE_EDR_002.webp","CORE_EDR_003":"CORE_EDR_003.webp","CORE_EDR_004_2026":"CORE_EDR_004_2026.webp","CORE_ETC_111":"CORE_ETC_111.webp","CORE_ETC_523":"CORE_ETC_523.webp","CORE_EX1_002":"CORE_EX1_002.webp","CORE_EX1_005":"CORE_EX1_005.webp","CORE_EX1_007":"CORE_EX1_007.webp","CORE_EX1_008":"CORE_EX1_008.webp","CORE_EX1_010":"CORE_EX1_010.webp","CORE_EX1_011":"CORE_EX1_011.webp","CORE_EX1_012":"CORE_EX1_012.webp","CORE_EX1_014":"CORE_EX1_014.webp","CORE_EX1_017":"CORE_EX1_017.webp","CORE_EX1_028":"CORE_EX1_028.webp","CORE_EX1_043":"CORE_EX1_043.webp","CORE_EX1_058":"CORE_EX1_058.webp","CORE_EX1_059":"CORE_EX1_059.webp","CORE_EX1_082":"CORE_EX1_082.webp","CORE_EX1_096":"CORE_EX1_096.webp","CORE_EX1_100":"CORE_EX1_100.webp","CORE_EX1_103":"CORE_EX1_103.webp","CORE_EX1_110":"CORE_EX1_110.webp","CORE_EX1_129":"CORE_EX1_129.webp","CORE_EX1_131":"CORE_EX1_131.webp","CORE_EX1_134":"CORE_EX1_134.webp","CORE_EX1_145":"CORE_EX1_145.webp","CORE_EX1_154":"CORE_EX1_154.webp","CORE_EX1_160":"CORE_EX1_160.webp","CORE_EX1_162":"CORE_EX1_162.webp","CORE_EX1_169":"CORE_EX1_169.webp","CORE_EX1_189":"CORE_EX1_189.webp","CORE_EX1_193":"CORE_EX1_193.webp","CORE_EX1_197":"CORE_EX1_197.webp","CORE_EX1_198":"CORE_EX1_198.webp","CORE_EX1_238":"CORE_EX1_238.webp","CORE_EX1_246":"CORE_EX1_246.webp","CORE_EX1_250":"CORE_EX1_250.webp","CORE_EX1_259":"CORE_EX1_259.webp","CORE_EX1_278":"CORE_EX1_278.webp","CORE_EX1_279":"CORE_EX1_279.webp","CORE_EX1_287":"CORE_EX1_287.webp","CORE_EX1_289":"CORE_EX1_289.webp","CORE_EX1_302":"CORE_EX1_302.webp","CORE_EX1_309":"CORE_EX1_309.webp","CORE_EX1_310":"CORE_EX1_310.webp","CORE_EX1_312":"CORE_EX1_312.webp","CORE_EX1_319":"CORE_EX1_319.webp","CORE_EX1_323":"CORE_EX1_323.webp","CORE_EX1_362":"CORE_EX1_362.webp","CORE_EX1_383":"CORE_EX1_383.webp","CORE_EX1_391":"CORE_EX1_391.webp","CORE_EX1_400":"CORE_EX1_400.webp","CORE_EX1_414":"CORE_EX1_414.webp","CORE_EX1_506":"CORE_EX1_506.webp","CORE_EX1_506a":"CORE_EX1_506a.webp","CORE_EX1_507":"CORE_EX1_507.webp","CORE_EX1_509":"CORE_EX1_509.webp","CORE_EX1_522":"CORE_EX1_522.webp","CORE_EX1_543":"CORE_EX1_543.webp","CORE_EX1_559":"CORE_EX1_559.webp","CORE_EX1_586":"CORE_EX1_586.webp","CORE_EX1_604":"CORE_EX1_604.webp","CORE_EX1_606":"CORE_EX1_606.webp","CORE_EX1_610":"CORE_EX1_610.webp","CORE_EX1_611":"CORE_EX1_611.webp","CORE_EX1_619":"CORE_EX1_619.webp","CORE_GIL_531":"CORE_GIL_531.webp","CORE_GIL_534":"CORE_GIL_534.webp","CORE_GIL_558":"CORE_GIL_558.webp","CORE_GIL_577":"CORE_GIL_577.webp","CORE_GIL_622":"CORE_GIL_622.webp","CORE_GIL_623":"CORE_GIL_623.webp","CORE_GIL_667":"CORE_GIL_667.webp","CORE_GIL_836":"CORE_GIL_836.webp","CORE_GVG_044":"CORE_GVG_044.webp","CORE_GVG_059":"CORE_GVG_059.webp","CORE_GVG_061":"CORE_GVG_061.webp","CORE_GVG_076":"CORE_GVG_076.webp","CORE_GVG_085":"CORE_GVG_085.webp","CORE_GVG_103":"CORE_GVG_103.webp","CORE_GVG_114":"CORE_GVG_114.webp","CORE_ICC_021":"CORE_ICC_021.webp","CORE_ICC_023":"CORE_ICC_023.webp","CORE_ICC_032":"CORE_ICC_032.webp","CORE_ICC_038":"CORE_ICC_038.webp","CORE_ICC_055":"CORE_ICC_055.webp","CORE_ICC_085":"CORE_ICC_085.webp","CORE_ICC_099":"CORE_ICC_099.webp","CORE_ICC_210":"CORE_ICC_210.webp","CORE_ICC_212":"CORE_ICC_212.webp","CORE_ICC_214":"CORE_ICC_214.webp","CORE_ICC_220":"CORE_ICC_220.webp","CORE_ICC_407":"CORE_ICC_407.webp","CORE_ICC_419":"CORE_ICC_419.webp","CORE_ICC_820":"CORE_ICC_820.webp","CORE_ICC_905":"CORE_ICC_905.webp","CORE_KAR_057":"CORE_KAR_057.webp","CORE_KAR_061":"CORE_KAR_061.webp","CORE_KAR_062":"CORE_KAR_062.webp","CORE_KAR_069":"CORE_KAR_069.webp","CORE_KAR_077":"CORE_KAR_077.webp","CORE_KAR_300":"CORE_KAR_300.webp","CORE_LOEA10_3":"CORE_LOEA10_3.webp","CORE_LOE_039":"CORE_LOE_039.webp","CORE_LOOT_013":"CORE_LOOT_013.webp","CORE_LOOT_044":"CORE_LOOT_044.webp","CORE_LOOT_101":"CORE_LOOT_101.webp","CORE_LOOT_125":"CORE_LOOT_125.webp","CORE_LOOT_137":"CORE_LOOT_137.webp","CORE_LOOT_309":"CORE_LOOT_309.webp","CORE_LOOT_368":"CORE_LOOT_368.webp","CORE_LOOT_373":"CORE_LOOT_373.webp","CORE_LOOT_413":"CORE_LOOT_413.webp","CORE_MAW_034":"CORE_MAW_034.webp","CORE_NEW1_010":"CORE_NEW1_010.webp","CORE_NEW1_018":"CORE_NEW1_018.webp","CORE_NEW1_020":"CORE_NEW1_020.webp","CORE_NEW1_021":"CORE_NEW1_021.webp","CORE_NEW1_022":"CORE_NEW1_022.webp","CORE_NEW1_023":"CORE_NEW1_023.webp","CORE_NEW1_027":"CORE_NEW1_027.webp","CORE_NEW1_031":"CORE_NEW1_031.webp","CORE_NX2_028":"CORE_NX2_028.webp","CORE_OG_031":"CORE_OG_031.webp","CORE_OG_044":"CORE_OG_044.webp","CORE_OG_047":"CORE_OG_047.webp","CORE_OG_149":"CORE_OG_149.webp","CORE_OG_211":"CORE_OG_211.webp","CORE_OG_218":"CORE_OG_218.webp","CORE_ONY_018":"CORE_ONY_018.webp","CORE_ONY_022":"CORE_ONY_022.webp","CORE_ONY_024":"CORE_ONY_024.webp","CORE_REV_023":"CORE_REV_023.webp","CORE_REV_308":"CORE_REV_308.webp","CORE_REV_311":"CORE_REV_311.webp","CORE_REV_365":"CORE_REV_365.webp","CORE_REV_375":"CORE_REV_375.webp","CORE_REV_906":"CORE_REV_906.webp","CORE_REV_946":"CORE_REV_946.webp","CORE_REV_990":"CORE_REV_990.webp","CORE_RLK_062":"CORE_RLK_062.webp","CORE_RLK_063":"CORE_RLK_063.webp","CORE_RLK_066":"CORE_RLK_066.webp","CORE_RLK_083":"CORE_RLK_083.webp","CORE_RLK_086":"CORE_RLK_086.webp","CORE_RLK_087":"CORE_RLK_087.webp","CORE_RLK_116":"CORE_RLK_116.webp","CORE_RLK_118":"CORE_RLK_118.webp","CORE_RLK_121":"CORE_RLK_121.webp","CORE_RLK_505":"CORE_RLK_505.webp","CORE_RLK_506":"CORE_RLK_506.webp","CORE_RLK_567":"CORE_RLK_567.webp","CORE_RLK_657":"CORE_RLK_657.webp","CORE_RLK_706":"CORE_RLK_706.webp","CORE_RLK_712":"CORE_RLK_712.webp","CORE_RLK_745":"CORE_RLK_745.webp","CORE_RLK_814":"CORE_RLK_814.webp","CORE_SCH_181":"CORE_SCH_181.webp","CORE_SCH_512":"CORE_SCH_512.webp","CORE_SCH_605":"CORE_SCH_605.webp","CORE_SCH_713":"CORE_SCH_713.webp","CORE_SCH_717":"CORE_SCH_717.webp","CORE_SW_047":"CORE_SW_047.webp","CORE_SW_066":"CORE_SW_066.webp","CORE_SW_068":"CORE_SW_068.webp","CORE_SW_072":"CORE_SW_072.webp","CORE_SW_088":"CORE_SW_088.webp","CORE_SW_108":"CORE_SW_108.webp","CORE_SW_429":"CORE_SW_429.webp","CORE_SW_439":"CORE_SW_439.webp","CORE_SW_442":"CORE_SW_442.webp","CORE_TID_931":"CORE_TID_931.webp","CORE_TRL_111":"CORE_TRL_111.webp","CORE_TRL_240":"CORE_TRL_240.webp","CORE_TRL_307":"CORE_TRL_307.webp","CORE_TRL_345":"CORE_TRL_345.webp","CORE_TRL_900":"CORE_TRL_900.webp","CORE_TSC_076":"CORE_TSC_076.webp","CORE_TSC_650":"CORE_TSC_650.webp","CORE_TTN_843":"CORE_TTN_843.webp","CORE_TTN_866":"CORE_TTN_866.webp","CORE_ULD_133":"CORE_ULD_133.webp","CORE_ULD_152":"CORE_ULD_152.webp","CORE_ULD_165":"CORE_ULD_165.webp","CORE_ULD_178":"CORE_ULD_178.webp","CORE_ULD_191":"CORE_ULD_191.webp","CORE_ULD_271":"CORE_ULD_271.webp","CORE_ULD_280":"CORE_ULD_280.webp","CORE_ULD_723":"CORE_ULD_723.webp","CORE_UNG_084":"CORE_UNG_084.webp","CORE_UNG_205":"CORE_UNG_205.webp","CORE_UNG_809":"CORE_UNG_809.webp","CORE_UNG_813":"CORE_UNG_813.webp","CORE_UNG_848":"CORE_UNG_848.webp","CORE_UNG_912":"CORE_UNG_912.webp","CORE_UNG_928":"CORE_UNG_928.webp","CORE_UNG_952":"CORE_UNG_952.webp","CORE_WC_042":"CORE_WC_042.webp","CORE_WC_701":"CORE_WC_701.webp","CORE_WON_096":"CORE_WON_096.webp","CORE_WON_141":"CORE_WON_141.webp","CORE_WON_145":"CORE_WON_145.webp","CORE_WON_337":"CORE_WON_337.webp","CORE_WON_350":"CORE_WON_350.webp","CORE_WON_351":"CORE_WON_351.webp","CORE_WW_329":"CORE_WW_329.webp","CORE_WW_374":"CORE_WW_374.webp","CORE_YOD_026":"CORE_YOD_026.webp","CORE_YOP_001":"CORE_YOP_001.webp","CORE_YOP_034":"CORE_YOP_034.webp","CS1_042":"CS1_042.webp","CS1_069":"CS1_069.webp","CS1_112":"CS1_112.webp","CS1_129":"CS1_129.webp","CS2_007":"CS2_007.webp","CS2_008":"CS2_008.webp","CS2_009":"CS2_009.webp","CS2_013":"CS2_013.webp","CS2_013t":"CS2_013t.webp","CS2_022":"CS2_022.webp","CS2_023":"CS2_023.webp","CS2_024":"CS2_024.webp","CS2_025":"CS2_025.webp","CS2_026":"CS2_026.webp","CS2_027":"CS2_027.webp","CS2_028":"CS2_028.webp","CS2_029":"CS2_029.webp","CS2_031":"CS2_031.webp","CS2_032":"CS2_032.webp","CS2_033":"CS2_033.webp","CS2_039":"CS2_039.webp","CS2_041":"CS2_041.webp","CS2_042":"CS2_042.webp","CS2_045":"CS2_045.webp","CS2_050":"CS2_050.webp","CS2_051":"CS2_051.webp","CS2_052":"CS2_052.webp","CS2_058":"CS2_058.webp","CS2_059":"CS2_059.webp","CS2_064":"CS2_064.webp","CS2_065":"CS2_065.webp","CS2_074":"CS2_074.webp","CS2_082":"CS2_082.webp","CS2_082_H1":"CS2_082_H1.webp","CS2_088":"CS2_088.webp","CS2_091":"CS2_091.webp","CS2_101t":"CS2_101t.webp","CS2_106":"CS2_106.webp","CS2_117":"CS2_117.webp","CS2_118":"CS2_118.webp","CS2_119":"CS2_119.webp","CS2_120":"CS2_120.webp","CS2_122":"CS2_122.webp","CS2_125":"CS2_125.webp","CS2_127":"CS2_127.webp","CS2_146":"CS2_146.webp","CS2_150":"CS2_150.webp","CS2_151":"CS2_151.webp","CS2_152":"CS2_152.webp","CS2_168":"CS2_168.webp","CS2_169":"CS2_169.webp","CS2_171":"CS2_171.webp","CS2_172":"CS2_172.webp","CS2_179":"CS2_179.webp","CS2_181":"CS2_181.webp","CS2_182":"CS2_182.webp","CS2_187":"CS2_187.webp","CS2_188":"CS2_188.webp","CS2_189":"CS2_189.webp","CS2_203":"CS2_203.webp","CS2_222":"CS2_222.webp","CS2_226":"CS2_226.webp","CS2_227":"CS2_227.webp","CS2_231":"CS2_231.webp","CS2_235":"CS2_235.webp","CS2_236":"CS2_236.webp","CS2_mirror":"CS2_mirror.webp","CS2_tk1":"CS2_tk1.webp","CS3_002t":"CS3_002t.webp","CS3_005":"CS3_005.webp","CS3_007":"CS3_007.webp","CS3_008":"CS3_008.webp","CS3_014":"CS3_014.webp","CS3_016":"CS3_016.webp","CS3_019":"CS3_019.webp","CS3_020":"CS3_020.webp","CS3_022":"CS3_022.webp","CS3_024":"CS3_024.webp","CS3_025":"CS3_025.webp","CS3_035":"CS3_035.webp","CS3_036":"CS3_036.webp","CS3_038":"CS3_038.webp","Core_CS2_008":"Core_CS2_008.webp","Core_CS2_200":"Core_CS2_200.webp","Core_LOE_115":"Core_LOE_115.webp","Core_UNG_019":"Core_UNG_019.webp","Core_UNG_072":"Core_UNG_072.webp","DAL_009":"DAL_009.webp","DAL_039":"DAL_039.webp","DAL_064":"DAL_064.webp","DAL_070":"DAL_070.webp","DAL_071":"DAL_071.webp","DAL_077":"DAL_077.webp","DAL_085":"DAL_085.webp","DAL_147":"DAL_147.webp","DAL_177":"DAL_177.webp","DAL_177ts":"DAL_177ts.webp","DAL_256":"DAL_256.webp","DAL_256t2":"DAL_256t2.webp","DAL_256ts":"DAL_256ts.webp","DAL_350":"DAL_350.webp","DAL_350a":"DAL_350a.webp","DAL_350b":"DAL_350b.webp","DAL_351":"DAL_351.webp","DAL_351ts":"DAL_351ts.webp","DAL_352":"DAL_352.webp","DAL_354":"DAL_354.webp","DAL_354t":"DAL_354t.webp","DAL_376":"DAL_376.webp","DAL_379":"DAL_379.webp","DAL_379t":"DAL_379t.webp","DAL_422":"DAL_422.webp","DAL_432":"DAL_432.webp","DAL_433":"DAL_433.webp","DAL_544":"DAL_544.webp","DAL_546":"DAL_546.webp","DAL_548":"DAL_548.webp","DAL_553":"DAL_553.webp","DAL_554":"DAL_554.webp","DAL_554t":"DAL_554t.webp","DAL_558":"DAL_558.webp","DAL_570":"DAL_570.webp","DAL_573":"DAL_573.webp","DAL_575":"DAL_575.webp","DAL_577":"DAL_577.webp","DAL_577ts":"DAL_577ts.webp","DAL_578":"DAL_578.webp","DAL_581":"DAL_581.webp","DAL_587":"DAL_587.webp","DAL_607":"DAL_607.webp","DAL_608":"DAL_608.webp","DAL_609":"DAL_609.webp","DAL_613":"DAL_613.webp","DAL_614":"DAL_614.webp","DAL_615":"DAL_615.webp","DAL_719":"DAL_719.webp","DAL_721":"DAL_721.webp","DAL_726":"DAL_726.webp","DAL_729":"DAL_729.webp","DAL_739":"DAL_739.webp","DAL_741":"DAL_741.webp","DAL_749":"DAL_749.webp","DAL_752":"DAL_752.webp","DED_001":"DED_001.webp","DED_001at":"DED_001at.webp","DED_001bt":"DED_001bt.webp","DED_001c":"DED_001c.webp","DED_002":"DED_002.webp","DED_006":"DED_006.webp","DED_007":"DED_007.webp","DED_503":"DED_503.webp","DED_509":"DED_509.webp","DED_517":"DED_517.webp","DED_517t":"DED_517t.webp","DED_522":"DED_522.webp","DED_522t":"DED_522t.webp","DED_523":"DED_523.webp","DEEP_000":"DEEP_000.webp","DEEP_002":"DEEP_002.webp","DEEP_002t":"DEEP_002t.webp","DEEP_002t2":"DEEP_002t2.webp","DEEP_002t3":"DEEP_002t3.webp","DEEP_003":"DEEP_003.webp","DEEP_004":"DEEP_004.webp","DEEP_006":"DEEP_006.webp","DEEP_007":"DEEP_007.webp","DEEP_009":"DEEP_009.webp","DEEP_010":"DEEP_010.webp","DEEP_012":"DEEP_012.webp","DEEP_015":"DEEP_015.webp","DEEP_020":"DEEP_020.webp","DEEP_026":"DEEP_026.webp","DEEP_028":"DEEP_028.webp","DEEP_028t":"DEEP_028t.webp","DEEP_031":"DEEP_031.webp","DEEP_032":"DEEP_032.webp","DEEP_036":"DEEP_036.webp","DEEP_999t1":"DEEP_999t1.webp","DEEP_999t2":"DEEP_999t2.webp","DEEP_999t3":"DEEP_999t3.webp","DEEP_999t4":"DEEP_999t4.webp","DEEP_999t5":"DEEP_999t5.webp","DINO_130":"DINO_130.webp","DINO_130t":"DINO_130t.webp","DINO_131":"DINO_131.webp","DINO_132":"DINO_132.webp","DINO_136":"DINO_136.webp","DINO_136t":"DINO_136t.webp","DINO_137":"DINO_137.webp","DINO_138":"DINO_138.webp","DINO_400":"DINO_400.webp","DINO_401":"DINO_401.webp","DINO_402":"DINO_402.webp","DINO_403":"DINO_403.webp","DINO_404":"DINO_404.webp","DINO_405":"DINO_405.webp","DINO_406":"DINO_406.webp","DINO_407":"DINO_407.webp","DINO_408":"DINO_408.webp","DINO_409":"DINO_409.webp","DINO_410":"DINO_410.webp","DINO_410t":"DINO_410t.webp","DINO_410t2":"DINO_410t2.webp","DINO_410t3":"DINO_410t3.webp","DINO_410t4":"DINO_410t4.webp","DINO_410t5":"DINO_410t5.webp","DINO_411":"DINO_411.webp","DINO_412":"DINO_412.webp","DINO_413":"DINO_413.webp","DINO_414":"DINO_414.webp","DINO_415":"DINO_415.webp","DINO_416":"DINO_416.webp","DINO_417":"DINO_417.webp","DINO_419":"DINO_419.webp","DINO_421":"DINO_421.webp","DINO_422":"DINO_422.webp","DINO_424":"DINO_424.webp","DINO_426":"DINO_426.webp","DINO_427":"DINO_427.webp","DINO_428":"DINO_428.webp","DINO_429":"DINO_429.webp","DINO_430":"DINO_430.webp","DINO_431":"DINO_431.webp","DINO_432":"DINO_432.webp","DINO_433":"DINO_433.webp","DINO_434":"DINO_434.webp","DINO_435":"DINO_435.webp","DMF_004":"DMF_004.webp","DMF_004t1":"DMF_004t1.webp","DMF_004t2":"DMF_004t2.webp","DMF_004t3":"DMF_004t3.webp","DMF_004t4":"DMF_004t4.webp","DMF_004t5":"DMF_004t5.webp","DMF_004t6":"DMF_004t6.webp","DMF_056":"DMF_056.webp","DMF_057":"DMF_057.webp","DMF_058":"DMF_058.webp","DMF_061t2":"DMF_061t2.webp","DMF_064":"DMF_064.webp","DMF_064t":"DMF_064t.webp","DMF_067":"DMF_067.webp","DMF_070":"DMF_070.webp","DMF_071":"DMF_071.webp","DMF_073":"DMF_073.webp","DMF_073t":"DMF_073t.webp","DMF_089":"DMF_089.webp","DMF_103":"DMF_103.webp","DMF_104":"DMF_104.webp","DMF_104t":"DMF_104t.webp","DMF_105":"DMF_105.webp","DMF_105t":"DMF_105t.webp","DMF_107":"DMF_107.webp","DMF_108":"DMF_108.webp","DMF_116":"DMF_116.webp","DMF_118":"DMF_118.webp","DMF_118t":"DMF_118t.webp","DMF_121":"DMF_121.webp","DMF_122":"DMF_122.webp","DMF_123":"DMF_123.webp","DMF_124":"DMF_124.webp","DMF_124t":"DMF_124t.webp","DMF_125":"DMF_125.webp","DMF_188":"DMF_188.webp","DMF_190":"DMF_190.webp","DMF_231":"DMF_231.webp","DMF_236":"DMF_236.webp","DMF_240":"DMF_240.webp","DMF_241":"DMF_241.webp","DMF_248":"DMF_248.webp","DMF_248t":"DMF_248t.webp","DMF_513":"DMF_513.webp","DMF_516":"DMF_516.webp","DMF_519":"DMF_519.webp","DMF_525":"DMF_525.webp","DMF_529":"DMF_529.webp","DMF_532":"DMF_532.webp","DMF_701":"DMF_701.webp","DMF_701t":"DMF_701t.webp","DMF_702":"DMF_702.webp","DMF_708":"DMF_708.webp","DMF_709":"DMF_709.webp","DMF_732":"DMF_732.webp","DMF_733":"DMF_733.webp","DMF_734":"DMF_734.webp","DREAM_01":"DREAM_01.webp","DREAM_02":"DREAM_02.webp","DREAM_03":"DREAM_03.webp","DREAM_04":"DREAM_04.webp","DREAM_05":"DREAM_05.webp","DRG_006":"DRG_006.webp","DRG_008":"DRG_008.webp","DRG_024":"DRG_024.webp","DRG_026":"DRG_026.webp","DRG_035":"DRG_035.webp","DRG_035t":"DRG_035t.webp","DRG_036":"DRG_036.webp","DRG_036t":"DRG_036t.webp","DRG_037":"DRG_037.webp","DRG_052":"DRG_052.webp","DRG_054":"DRG_054.webp","DRG_057":"DRG_057.webp","DRG_065":"DRG_065.webp","DRG_066":"DRG_066.webp","DRG_068":"DRG_068.webp","DRG_069":"DRG_069.webp","DRG_078":"DRG_078.webp","DRG_089":"DRG_089.webp","DRG_091":"DRG_091.webp","DRG_091t":"DRG_091t.webp","DRG_095":"DRG_095.webp","DRG_104":"DRG_104.webp","DRG_104t2":"DRG_104t2.webp","DRG_106":"DRG_106.webp","DRG_107":"DRG_107.webp","DRG_208":"DRG_208.webp","DRG_209":"DRG_209.webp","DRG_209t":"DRG_209t.webp","DRG_211":"DRG_211.webp","DRG_215":"DRG_215.webp","DRG_216":"DRG_216.webp","DRG_219":"DRG_219.webp","DRG_224":"DRG_224.webp","DRG_224t":"DRG_224t.webp","DRG_224t2":"DRG_224t2.webp","DRG_225":"DRG_225.webp","DRG_225t":"DRG_225t.webp","DRG_226":"DRG_226.webp","DRG_235":"DRG_235.webp","DRG_239":"DRG_239.webp","DRG_253":"DRG_253.webp","DRG_254":"DRG_254.webp","DRG_256":"DRG_256.webp","DRG_257":"DRG_257.webp","DRG_270":"DRG_270.webp","DRG_270t1":"DRG_270t1.webp","DRG_270t11":"DRG_270t11.webp","DRG_270t2":"DRG_270t2.webp","DRG_270t4":"DRG_270t4.webp","DRG_270t5":"DRG_270t5.webp","DRG_270t6":"DRG_270t6.webp","DRG_270t6t":"DRG_270t6t.webp","DRG_270t7":"DRG_270t7.webp","DRG_270t8":"DRG_270t8.webp","DRG_270t9":"DRG_270t9.webp","DRG_303":"DRG_303.webp","DRG_308":"DRG_308.webp","DRG_309":"DRG_309.webp","DRG_311":"DRG_311.webp","DRG_311a":"DRG_311a.webp","DRG_311b":"DRG_311b.webp","DRG_311t":"DRG_311t.webp","DRG_314":"DRG_314.webp","DRG_315":"DRG_315.webp","DRG_318":"DRG_318.webp","DRG_319":"DRG_319.webp","DRG_320":"DRG_320.webp","DRG_320t":"DRG_320t.webp","DRG_321":"DRG_321.webp","DRG_323":"DRG_323.webp","DRG_323t":"DRG_323t.webp","DRG_324":"DRG_324.webp","DRG_402":"DRG_402.webp","DS1_175":"DS1_175.webp","DS1_185":"DS1_185.webp","EDR_000":"EDR_000.webp","EDR_001":"EDR_001.webp","EDR_014":"EDR_014.webp","EDR_031":"EDR_031.webp","EDR_060":"EDR_060.webp","EDR_102":"EDR_102.webp","EDR_105":"EDR_105.webp","EDR_110":"EDR_110.webp","EDR_209":"EDR_209.webp","EDR_209t5":"EDR_209t5.webp","EDR_226":"EDR_226.webp","EDR_227":"EDR_227.webp","EDR_230":"EDR_230.webp","EDR_231":"EDR_231.webp","EDR_232":"EDR_232.webp","EDR_233":"EDR_233.webp","EDR_233a":"EDR_233a.webp","EDR_233b":"EDR_233b.webp","EDR_233t2":"EDR_233t2.webp","EDR_234":"EDR_234.webp","EDR_238":"EDR_238.webp","EDR_251":"EDR_251.webp","EDR_252":"EDR_252.webp","EDR_253":"EDR_253.webp","EDR_254":"EDR_254.webp","EDR_255":"EDR_255.webp","EDR_256":"EDR_256.webp","EDR_257":"EDR_257.webp","EDR_258":"EDR_258.webp","EDR_259":"EDR_259.webp","EDR_259e1":"EDR_259e1.webp","EDR_260":"EDR_260.webp","EDR_260t":"EDR_260t.webp","EDR_261":"EDR_261.webp","EDR_262":"EDR_262.webp","EDR_263":"EDR_263.webp","EDR_263a":"EDR_263a.webp","EDR_263b":"EDR_263b.webp","EDR_264":"EDR_264.webp","EDR_270":"EDR_270.webp","EDR_271":"EDR_271.webp","EDR_271t":"EDR_271t.webp","EDR_272":"EDR_272.webp","EDR_273":"EDR_273.webp","EDR_416":"EDR_416.webp","EDR_416t":"EDR_416t.webp","EDR_421":"EDR_421.webp","EDR_430":"EDR_430.webp","EDR_445p":"EDR_445p.webp","EDR_445pt3":"EDR_445pt3.webp","EDR_448p":"EDR_448p.webp","EDR_449":"EDR_449.webp","EDR_449p":"EDR_449p.webp","EDR_451":"EDR_451.webp","EDR_453":"EDR_453.webp","EDR_454":"EDR_454.webp","EDR_454t":"EDR_454t.webp","EDR_455":"EDR_455.webp","EDR_456":"EDR_456.webp","EDR_457":"EDR_457.webp","EDR_457t":"EDR_457t.webp","EDR_459":"EDR_459.webp","EDR_460":"EDR_460.webp","EDR_460t":"EDR_460t.webp","EDR_461":"EDR_461.webp","EDR_461t":"EDR_461t.webp","EDR_462":"EDR_462.webp","EDR_463":"EDR_463.webp","EDR_463a":"EDR_463a.webp","EDR_463b":"EDR_463b.webp","EDR_464":"EDR_464.webp","EDR_465":"EDR_465.webp","EDR_468":"EDR_468.webp","EDR_469":"EDR_469.webp","EDR_470":"EDR_470.webp","EDR_471":"EDR_471.webp","EDR_472":"EDR_472.webp","EDR_476":"EDR_476.webp","EDR_477":"EDR_477.webp","EDR_480":"EDR_480.webp","EDR_481":"EDR_481.webp","EDR_482":"EDR_482.webp","EDR_483":"EDR_483.webp","EDR_484":"EDR_484.webp","EDR_485":"EDR_485.webp","EDR_486":"EDR_486.webp","EDR_487":"EDR_487.webp","EDR_488":"EDR_488.webp","EDR_489":"EDR_489.webp","EDR_490":"EDR_490.webp","EDR_490a":"EDR_490a.webp","EDR_490b":"EDR_490b.webp","EDR_490t":"EDR_490t.webp","EDR_491":"EDR_491.webp","EDR_492":"EDR_492.webp","EDR_492t":"EDR_492t.webp","EDR_493":"EDR_493.webp","EDR_494":"EDR_494.webp","EDR_495":"EDR_495.webp","EDR_517":"EDR_517.webp","EDR_517A":"EDR_517A.webp","EDR_517B":"EDR_517B.webp","EDR_518":"EDR_518.webp","EDR_519":"EDR_519.webp","EDR_520":"EDR_520.webp","EDR_521":"EDR_521.webp","EDR_522":"EDR_522.webp","EDR_523":"EDR_523.webp","EDR_523t":"EDR_523t.webp","EDR_524":"EDR_524.webp","EDR_525":"EDR_525.webp","EDR_525A":"EDR_525A.webp","EDR_525B":"EDR_525B.webp","EDR_526":"EDR_526.webp","EDR_527":"EDR_527.webp","EDR_528":"EDR_528.webp","EDR_529":"EDR_529.webp","EDR_530":"EDR_530.webp","EDR_531":"EDR_531.webp","EDR_540":"EDR_540.webp","EDR_570":"EDR_570.webp","EDR_570A":"EDR_570A.webp","EDR_570B":"EDR_570B.webp","EDR_571":"EDR_571.webp","EDR_572":"EDR_572.webp","EDR_598":"EDR_598.webp","EDR_654":"EDR_654.webp","EDR_780":"EDR_780.webp","EDR_781":"EDR_781.webp","EDR_800":"EDR_800.webp","EDR_804":"EDR_804.webp","EDR_810":"EDR_810.webp","EDR_810t":"EDR_810t.webp","EDR_811":"EDR_811.webp","EDR_812":"EDR_812.webp","EDR_813":"EDR_813.webp","EDR_813a":"EDR_813a.webp","EDR_813at":"EDR_813at.webp","EDR_813b":"EDR_813b.webp","EDR_814":"EDR_814.webp","EDR_815":"EDR_815.webp","EDR_816":"EDR_816.webp","EDR_817":"EDR_817.webp","EDR_818":"EDR_818.webp","EDR_818t":"EDR_818t.webp","EDR_819":"EDR_819.webp","EDR_820":"EDR_820.webp","EDR_820a":"EDR_820a.webp","EDR_820b":"EDR_820b.webp","EDR_840":"EDR_840.webp","EDR_840t":"EDR_840t.webp","EDR_840t1":"EDR_840t1.webp","EDR_840t2":"EDR_840t2.webp","EDR_841":"EDR_841.webp","EDR_842":"EDR_842.webp","EDR_843":"EDR_843.webp","EDR_843a":"EDR_843a.webp","EDR_843b":"EDR_843b.webp","EDR_843t1":"EDR_843t1.webp","EDR_844":"EDR_844.webp","EDR_845":"EDR_845.webp","EDR_846":"EDR_846.webp","EDR_846t1":"EDR_846t1.webp","EDR_846t2":"EDR_846t2.webp","EDR_846t3":"EDR_846t3.webp","EDR_846t4":"EDR_846t4.webp","EDR_846t5":"EDR_846t5.webp","EDR_847":"EDR_847.webp","EDR_847p":"EDR_847p.webp","EDR_847pt2":"EDR_847pt2.webp","EDR_848":"EDR_848.webp","EDR_849":"EDR_849.webp","EDR_850p":"EDR_850p.webp","EDR_850pe":"EDR_850pe.webp","EDR_851p":"EDR_851p.webp","EDR_851t":"EDR_851t.webp","EDR_852":"EDR_852.webp","EDR_853":"EDR_853.webp","EDR_856":"EDR_856.webp","EDR_860":"EDR_860.webp","EDR_861":"EDR_861.webp","EDR_871":"EDR_871.webp","EDR_872":"EDR_872.webp","EDR_872A":"EDR_872A.webp","EDR_872B":"EDR_872B.webp","EDR_873":"EDR_873.webp","EDR_874":"EDR_874.webp","EDR_882":"EDR_882.webp","EDR_888":"EDR_888.webp","EDR_889":"EDR_889.webp","EDR_890":"EDR_890.webp","EDR_891":"EDR_891.webp","EDR_892":"EDR_892.webp","EDR_895":"EDR_895.webp","EDR_940":"EDR_940.webp","EDR_941":"EDR_941.webp","EDR_942":"EDR_942.webp","EDR_950":"EDR_950.webp","EDR_970":"EDR_970.webp","EDR_971":"EDR_971.webp","EDR_978":"EDR_978.webp","EDR_979":"EDR_979.webp","EDR_999":"EDR_999.webp","END_000":"END_000.webp","END_000p":"END_000p.webp","END_001":"END_001.webp","END_002":"END_002.webp","END_003":"END_003.webp","END_003p":"END_003p.webp","END_004":"END_004.webp","END_005":"END_005.webp","END_006":"END_006.webp","END_007":"END_007.webp","END_008":"END_008.webp","END_009":"END_009.webp","END_009t":"END_009t.webp","END_010":"END_010.webp","END_010a":"END_010a.webp","END_010b":"END_010b.webp","END_011":"END_011.webp","END_012":"END_012.webp","END_013":"END_013.webp","END_014":"END_014.webp","END_015":"END_015.webp","END_016":"END_016.webp","END_017":"END_017.webp","END_017t":"END_017t.webp","END_018":"END_018.webp","END_019":"END_019.webp","END_020":"END_020.webp","END_021":"END_021.webp","END_022":"END_022.webp","END_023":"END_023.webp","END_024":"END_024.webp","END_025":"END_025.webp","END_026":"END_026.webp","END_027":"END_027.webp","END_028":"END_028.webp","END_029":"END_029.webp","END_030":"END_030.webp","END_031":"END_031.webp","END_032":"END_032.webp","END_033":"END_033.webp","END_034":"END_034.webp","END_035":"END_035.webp","END_036":"END_036.webp","END_037":"END_037.webp","ETC_071":"ETC_071.webp","ETC_081":"ETC_081.webp","ETC_086":"ETC_086.webp","ETC_102":"ETC_102.webp","ETC_104":"ETC_104.webp","ETC_106":"ETC_106.webp","ETC_109":"ETC_109.webp","ETC_121":"ETC_121.webp","ETC_205":"ETC_205.webp","ETC_206":"ETC_206.webp","ETC_321":"ETC_321.webp","ETC_325":"ETC_325.webp","ETC_329":"ETC_329.webp","ETC_334":"ETC_334.webp","ETC_355":"ETC_355.webp","ETC_356":"ETC_356.webp","ETC_358":"ETC_358.webp","ETC_359":"ETC_359.webp","ETC_371":"ETC_371.webp","ETC_373":"ETC_373.webp","ETC_373a":"ETC_373a.webp","ETC_373b":"ETC_373b.webp","ETC_373t":"ETC_373t.webp","ETC_375":"ETC_375.webp","ETC_375a":"ETC_375a.webp","ETC_375b":"ETC_375b.webp","ETC_382":"ETC_382.webp","ETC_386":"ETC_386.webp","ETC_386t":"ETC_386t.webp","ETC_387":"ETC_387.webp","ETC_387b":"ETC_387b.webp","ETC_387bt":"ETC_387bt.webp","ETC_387c":"ETC_387c.webp","ETC_387ct":"ETC_387ct.webp","ETC_399":"ETC_399.webp","ETC_425":"ETC_425.webp","ETC_425t":"ETC_425t.webp","ETC_526":"ETC_526.webp","ETC_526t":"ETC_526t.webp","ETC_528":"ETC_528.webp","ETC_532":"ETC_532.webp","ETC_535":"ETC_535.webp","ETC_541":"ETC_541.webp","ETC_831":"ETC_831.webp","ETC_836":"ETC_836.webp","EX1_001":"EX1_001.webp","EX1_002":"EX1_002.webp","EX1_004":"EX1_004.webp","EX1_007":"EX1_007.webp","EX1_008":"EX1_008.webp","EX1_009":"EX1_009.webp","EX1_010":"EX1_010.webp","EX1_011":"EX1_011.webp","EX1_012":"EX1_012.webp","EX1_014":"EX1_014.webp","EX1_014t":"EX1_014t.webp","EX1_016":"EX1_016.webp","EX1_017":"EX1_017.webp","EX1_019":"EX1_019.webp","EX1_028":"EX1_028.webp","EX1_029":"EX1_029.webp","EX1_058":"EX1_058.webp","EX1_059":"EX1_059.webp","EX1_062":"EX1_062.webp","EX1_080":"EX1_080.webp","EX1_083":"EX1_083.webp","EX1_085":"EX1_085.webp","EX1_096":"EX1_096.webp","EX1_100":"EX1_100.webp","EX1_103":"EX1_103.webp","EX1_110":"EX1_110.webp","EX1_110t":"EX1_110t.webp","EX1_112":"EX1_112.webp","EX1_116":"EX1_116.webp","EX1_116t":"EX1_116t.webp","EX1_124":"EX1_124.webp","EX1_129":"EX1_129.webp","EX1_130":"EX1_130.webp","EX1_130a":"EX1_130a.webp","EX1_131":"EX1_131.webp","EX1_131t":"EX1_131t.webp","EX1_132":"EX1_132.webp","EX1_134":"EX1_134.webp","EX1_136":"EX1_136.webp","EX1_145":"EX1_145.webp","EX1_154":"EX1_154.webp","EX1_155":"EX1_155.webp","EX1_155a":"EX1_155a.webp","EX1_155b":"EX1_155b.webp","EX1_158":"EX1_158.webp","EX1_158t":"EX1_158t.webp","EX1_160t":"EX1_160t.webp","EX1_161":"EX1_161.webp","EX1_164":"EX1_164.webp","EX1_169":"EX1_169.webp","EX1_170":"EX1_170.webp","EX1_173":"EX1_173.webp","EX1_178":"EX1_178.webp","EX1_179":"EX1_179.webp","EX1_180":"EX1_180.webp","EX1_183":"EX1_183.webp","EX1_189":"EX1_189.webp","EX1_190":"EX1_190.webp","EX1_193":"EX1_193.webp","EX1_196":"EX1_196.webp","EX1_198":"EX1_198.webp","EX1_238":"EX1_238.webp","EX1_243":"EX1_243.webp","EX1_245":"EX1_245.webp","EX1_246":"EX1_246.webp","EX1_248":"EX1_248.webp","EX1_249":"EX1_249.webp","EX1_250":"EX1_250.webp","EX1_251":"EX1_251.webp","EX1_259":"EX1_259.webp","EX1_275":"EX1_275.webp","EX1_277":"EX1_277.webp","EX1_279":"EX1_279.webp","EX1_287":"EX1_287.webp","EX1_289":"EX1_289.webp","EX1_294":"EX1_294.webp","EX1_295":"EX1_295.webp","EX1_298":"EX1_298.webp","EX1_308":"EX1_308.webp","EX1_319":"EX1_319.webp","EX1_323w":"EX1_323w.webp","EX1_332":"EX1_332.webp","EX1_350":"EX1_350.webp","EX1_362":"EX1_362.webp","EX1_379":"EX1_379.webp","EX1_383":"EX1_383.webp","EX1_383t":"EX1_383t.webp","EX1_405":"EX1_405.webp","EX1_414":"EX1_414.webp","EX1_506a":"EX1_506a.webp","EX1_508":"EX1_508.webp","EX1_509":"EX1_509.webp","EX1_533":"EX1_533.webp","EX1_543":"EX1_543.webp","EX1_554":"EX1_554.webp","EX1_554t":"EX1_554t.webp","EX1_557":"EX1_557.webp","EX1_558":"EX1_558.webp","EX1_559":"EX1_559.webp","EX1_560":"EX1_560.webp","EX1_561":"EX1_561.webp","EX1_562":"EX1_562.webp","EX1_563":"EX1_563.webp","EX1_571":"EX1_571.webp","EX1_572":"EX1_572.webp","EX1_573":"EX1_573.webp","EX1_573t":"EX1_573t.webp","EX1_577":"EX1_577.webp","EX1_581":"EX1_581.webp","EX1_591":"EX1_591.webp","EX1_593":"EX1_593.webp","EX1_594":"EX1_594.webp","EX1_608":"EX1_608.webp","EX1_609":"EX1_609.webp","EX1_610":"EX1_610.webp","EX1_611":"EX1_611.webp","EX1_613":"EX1_613.webp","EX1_614":"EX1_614.webp","EX1_614t":"EX1_614t.webp","EX1_finkle":"EX1_finkle.webp","EX1_tk11":"EX1_tk11.webp","EX1_tk28":"EX1_tk28.webp","EX1_tk29":"EX1_tk29.webp","EX1_tk33":"EX1_tk33.webp","EX1_tk34":"EX1_tk34.webp","EX1_tk9":"EX1_tk9.webp","FIR_777":"FIR_777.webp","FIR_778":"FIR_778.webp","FIR_900":"FIR_900.webp","FIR_901":"FIR_901.webp","FIR_901t":"FIR_901t.webp","FIR_902":"FIR_902.webp","FIR_904":"FIR_904.webp","FIR_906":"FIR_906.webp","FIR_907":"FIR_907.webp","FIR_908":"FIR_908.webp","FIR_909":"FIR_909.webp","FIR_910":"FIR_910.webp","FIR_911":"FIR_911.webp","FIR_913":"FIR_913.webp","FIR_914":"FIR_914.webp","FIR_916":"FIR_916.webp","FIR_918":"FIR_918.webp","FIR_918t":"FIR_918t.webp","FIR_919":"FIR_919.webp","FIR_920":"FIR_920.webp","FIR_921":"FIR_921.webp","FIR_922":"FIR_922.webp","FIR_923":"FIR_923.webp","FIR_924":"FIR_924.webp","FIR_927":"FIR_927.webp","FIR_928":"FIR_928.webp","FIR_929":"FIR_929.webp","FIR_939":"FIR_939.webp","FIR_940":"FIR_940.webp","FIR_941":"FIR_941.webp","FIR_951":"FIR_951.webp","FIR_951t2":"FIR_951t2.webp","FIR_951t3":"FIR_951t3.webp","FIR_951t4":"FIR_951t4.webp","FIR_952":"FIR_952.webp","FIR_953":"FIR_953.webp","FIR_954":"FIR_954.webp","FIR_955":"FIR_955.webp","FIR_956":"FIR_956.webp","FIR_958":"FIR_958.webp","FIR_959":"FIR_959.webp","FIR_960":"FIR_960.webp","FIR_961":"FIR_961.webp","FP1_001":"FP1_001.webp","FP1_007":"FP1_007.webp","FP1_007t":"FP1_007t.webp","FP1_008":"FP1_008.webp","FP1_010":"FP1_010.webp","FP1_011":"FP1_011.webp","FP1_012":"FP1_012.webp","FP1_012t":"FP1_012t.webp","FP1_013":"FP1_013.webp","FP1_014":"FP1_014.webp","FP1_014t":"FP1_014t.webp","FP1_015":"FP1_015.webp","FP1_017":"FP1_017.webp","FP1_018":"FP1_018.webp","FP1_019":"FP1_019.webp","FP1_019t":"FP1_019t.webp","FP1_020":"FP1_020.webp","FP1_021":"FP1_021.webp","FP1_025":"FP1_025.webp","FP1_028":"FP1_028.webp","FP1_030":"FP1_030.webp","FP1_031":"FP1_031.webp","GAME_005":"GAME_005.webp","GDB_100":"GDB_100.webp","GDB_100a":"GDB_100a.webp","GDB_100b":"GDB_100b.webp","GDB_100c":"GDB_100c.webp","GDB_100t2":"GDB_100t2.webp","GDB_100t4":"GDB_100t4.webp","GDB_100t5":"GDB_100t5.webp","GDB_100t6":"GDB_100t6.webp","GDB_100t7":"GDB_100t7.webp","GDB_100t8":"GDB_100t8.webp","GDB_100t9":"GDB_100t9.webp","GDB_101":"GDB_101.webp","GDB_109":"GDB_109.webp","GDB_111":"GDB_111.webp","GDB_116":"GDB_116.webp","GDB_120":"GDB_120.webp","GDB_128":"GDB_128.webp","GDB_133":"GDB_133.webp","GDB_144":"GDB_144.webp","GDB_235":"GDB_235.webp","GDB_301":"GDB_301.webp","GDB_304":"GDB_304.webp","GDB_305":"GDB_305.webp","GDB_333":"GDB_333.webp","GDB_430":"GDB_430.webp","GDB_445":"GDB_445.webp","GDB_454":"GDB_454.webp","GDB_455":"GDB_455.webp","GDB_456":"GDB_456.webp","GDB_461":"GDB_461.webp","GDB_466":"GDB_466.webp","GDB_469":"GDB_469.webp","GDB_470":"GDB_470.webp","GDB_472":"GDB_472.webp","GDB_479":"GDB_479.webp","GDB_720":"GDB_720.webp","GDB_841":"GDB_841.webp","GDB_846":"GDB_846.webp","GDB_846hp":"GDB_846hp.webp","GDB_851":"GDB_851.webp","GDB_851a":"GDB_851a.webp","GDB_851b":"GDB_851b.webp","GDB_852":"GDB_852.webp","GDB_856":"GDB_856.webp","GDB_857":"GDB_857.webp","GDB_873":"GDB_873.webp","GDB_875":"GDB_875.webp","GDB_882":"GDB_882.webp","GDB_882t":"GDB_882t.webp","GDB_883":"GDB_883.webp","GIFT_02":"GIFT_02.webp","GIL_124":"GIL_124.webp","GIL_128":"GIL_128.webp","GIL_142":"GIL_142.webp","GIL_143":"GIL_143.webp","GIL_147":"GIL_147.webp","GIL_152":"GIL_152.webp","GIL_198":"GIL_198.webp","GIL_545":"GIL_545.webp","GIL_547":"GIL_547.webp","GIL_548":"GIL_548.webp","GIL_553":"GIL_553.webp","GIL_553t":"GIL_553t.webp","GIL_558":"GIL_558.webp","GIL_562":"GIL_562.webp","GIL_577":"GIL_577.webp","GIL_577t":"GIL_577t.webp","GIL_578":"GIL_578.webp","GIL_580":"GIL_580.webp","GIL_586":"GIL_586.webp","GIL_600":"GIL_600.webp","GIL_608":"GIL_608.webp","GIL_618":"GIL_618.webp","GIL_620":"GIL_620.webp","GIL_623":"GIL_623.webp","GIL_648":"GIL_648.webp","GIL_650":"GIL_650.webp","GIL_658":"GIL_658.webp","GIL_663":"GIL_663.webp","GIL_663t":"GIL_663t.webp","GIL_667":"GIL_667.webp","GIL_677":"GIL_677.webp","GIL_681":"GIL_681.webp","GIL_691":"GIL_691.webp","GIL_694":"GIL_694.webp","GIL_800":"GIL_800.webp","GIL_801":"GIL_801.webp","GIL_816":"GIL_816.webp","GIL_817":"GIL_817.webp","GIL_820":"GIL_820.webp","GIL_825":"GIL_825.webp","GIL_840":"GIL_840.webp","GIL_903":"GIL_903.webp","GVG_001":"GVG_001.webp","GVG_003":"GVG_003.webp","GVG_005":"GVG_005.webp","GVG_009":"GVG_009.webp","GVG_013":"GVG_013.webp","GVG_014":"GVG_014.webp","GVG_021":"GVG_021.webp","GVG_028":"GVG_028.webp","GVG_028t":"GVG_028t.webp","GVG_031":"GVG_031.webp","GVG_033":"GVG_033.webp","GVG_038":"GVG_038.webp","GVG_041":"GVG_041.webp","GVG_041a":"GVG_041a.webp","GVG_041b":"GVG_041b.webp","GVG_042":"GVG_042.webp","GVG_049":"GVG_049.webp","GVG_051":"GVG_051.webp","GVG_053":"GVG_053.webp","GVG_056":"GVG_056.webp","GVG_056t":"GVG_056t.webp","GVG_058":"GVG_058.webp","GVG_062":"GVG_062.webp","GVG_068":"GVG_068.webp","GVG_069":"GVG_069.webp","GVG_070":"GVG_070.webp","GVG_071":"GVG_071.webp","GVG_073":"GVG_073.webp","GVG_079":"GVG_079.webp","GVG_082":"GVG_082.webp","GVG_083":"GVG_083.webp","GVG_096":"GVG_096.webp","GVG_099":"GVG_099.webp","GVG_100":"GVG_100.webp","GVG_106":"GVG_106.webp","GVG_110":"GVG_110.webp","GVG_110t":"GVG_110t.webp","GVG_111":"GVG_111.webp","GVG_111t":"GVG_111t.webp","GVG_113":"GVG_113.webp","GVG_114":"GVG_114.webp","GVG_115":"GVG_115.webp","GVG_116":"GVG_116.webp","GVG_117":"GVG_117.webp","GVG_118":"GVG_118.webp","GVG_119":"GVG_119.webp","GVG_120":"GVG_120.webp","HERO_01":"HERO_01.webp","HERO_01bp":"HERO_01bp.webp","HERO_01bp2":"HERO_01bp2.webp","HERO_02":"HERO_02.webp","HERO_02bp":"HERO_02bp.webp","HERO_02bp2":"HERO_02bp2.webp","HERO_03":"HERO_03.webp","HERO_03bp":"HERO_03bp.webp","HERO_03bp2":"HERO_03bp2.webp","HERO_04":"HERO_04.webp","HERO_04bp":"HERO_04bp.webp","HERO_04bp2":"HERO_04bp2.webp","HERO_05":"HERO_05.webp","HERO_05bp":"HERO_05bp.webp","HERO_05bp2":"HERO_05bp2.webp","HERO_06":"HERO_06.webp","HERO_06bp":"HERO_06bp.webp","HERO_06bp2":"HERO_06bp2.webp","HERO_07":"HERO_07.webp","HERO_07bp":"HERO_07bp.webp","HERO_07bp2":"HERO_07bp2.webp","HERO_08":"HERO_08.webp","HERO_08bp":"HERO_08bp.webp","HERO_08bp2":"HERO_08bp2.webp","HERO_09":"HERO_09.webp","HERO_09bp":"HERO_09bp.webp","HERO_09bp2":"HERO_09bp2.webp","HERO_10":"HERO_10.webp","HERO_10bp":"HERO_10bp.webp","HERO_10bp2":"HERO_10bp2.webp","HERO_11":"HERO_11.webp","HERO_11bp":"HERO_11bp.webp","HERO_11bp2":"HERO_11bp2.webp","HERO_11bp2t":"HERO_11bp2t.webp","HERO_11bpt":"HERO_11bpt.webp","ICC_023":"ICC_023.webp","ICC_032":"ICC_032.webp","ICC_038":"ICC_038.webp","ICC_049":"ICC_049.webp","ICC_054":"ICC_054.webp","ICC_075":"ICC_075.webp","ICC_082":"ICC_082.webp","ICC_085t":"ICC_085t.webp","ICC_086":"ICC_086.webp","ICC_091":"ICC_091.webp","ICC_092":"ICC_092.webp","ICC_200":"ICC_200.webp","ICC_204":"ICC_204.webp","ICC_215":"ICC_215.webp","ICC_220":"ICC_220.webp","ICC_221":"ICC_221.webp","ICC_238":"ICC_238.webp","ICC_289":"ICC_289.webp","ICC_314":"ICC_314.webp","ICC_314t1":"ICC_314t1.webp","ICC_314t2":"ICC_314t2.webp","ICC_314t3":"ICC_314t3.webp","ICC_314t4":"ICC_314t4.webp","ICC_314t5":"ICC_314t5.webp","ICC_314t6":"ICC_314t6.webp","ICC_314t7":"ICC_314t7.webp","ICC_314t8":"ICC_314t8.webp","ICC_405":"ICC_405.webp","ICC_419":"ICC_419.webp","ICC_450":"ICC_450.webp","ICC_468":"ICC_468.webp","ICC_700":"ICC_700.webp","ICC_811":"ICC_811.webp","ICC_820":"ICC_820.webp","ICC_823":"ICC_823.webp","ICC_828t":"ICC_828t.webp","ICC_832t4":"ICC_832t4.webp","ICC_835":"ICC_835.webp","ICC_836":"ICC_836.webp","ICC_838":"ICC_838.webp","ICC_838t":"ICC_838t.webp","ICC_841":"ICC_841.webp","ICC_851":"ICC_851.webp","ICC_852":"ICC_852.webp","ICC_853":"ICC_853.webp","ICC_854":"ICC_854.webp","ICC_858":"ICC_858.webp","ICC_901":"ICC_901.webp","ICC_903":"ICC_903.webp","ICC_905":"ICC_905.webp","ICC_913":"ICC_913.webp","JAIL_007":"JAIL_007.webp","JAIL_029":"JAIL_029.webp","JAIL_030":"JAIL_030.webp","JAIL_035":"JAIL_035.webp","JAIL_101":"JAIL_101.webp","JAIL_118":"JAIL_118.webp","JAIL_122":"JAIL_122.webp","JAIL_123":"JAIL_123.webp","JAIL_125":"JAIL_125.webp","JAIL_200":"JAIL_200.webp","JAIL_201":"JAIL_201.webp","JAIL_201a":"JAIL_201a.webp","JAIL_201b":"JAIL_201b.webp","JAIL_202":"JAIL_202.webp","JAIL_204":"JAIL_204.webp","JAIL_205":"JAIL_205.webp","JAIL_206":"JAIL_206.webp","JAIL_225":"JAIL_225.webp","JAIL_303":"JAIL_303.webp","JAIL_307":"JAIL_307.webp","JAIL_311":"JAIL_311.webp","JAIL_312":"JAIL_312.webp","JAIL_313":"JAIL_313.webp","JAIL_315":"JAIL_315.webp","JAIL_319":"JAIL_319.webp","JAIL_319t":"JAIL_319t.webp","JAIL_321":"JAIL_321.webp","JAIL_326":"JAIL_326.webp","JAIL_327":"JAIL_327.webp","JAIL_328":"JAIL_328.webp","JAIL_329":"JAIL_329.webp","JAIL_330":"JAIL_330.webp","JAIL_376":"JAIL_376.webp","JAIL_377":"JAIL_377.webp","JAIL_379":"JAIL_379.webp","JAIL_380":"JAIL_380.webp","JAIL_384":"JAIL_384.webp","JAIL_386":"JAIL_386.webp","JAIL_386t":"JAIL_386t.webp","JAIL_387":"JAIL_387.webp","JAIL_395":"JAIL_395.webp","JAIL_397":"JAIL_397.webp","JAIL_398":"JAIL_398.webp","JAIL_399":"JAIL_399.webp","JAIL_399t1":"JAIL_399t1.webp","JAIL_407":"JAIL_407.webp","JAIL_421":"JAIL_421.webp","JAIL_430":"JAIL_430.webp","JAIL_432":"JAIL_432.webp","JAIL_433":"JAIL_433.webp","JAIL_434":"JAIL_434.webp","JAIL_435":"JAIL_435.webp","JAIL_436":"JAIL_436.webp","JAIL_436t":"JAIL_436t.webp","JAIL_436t2":"JAIL_436t2.webp","JAIL_440":"JAIL_440.webp","JAIL_441":"JAIL_441.webp","JAIL_442":"JAIL_442.webp","JAIL_443":"JAIL_443.webp","JAIL_443t":"JAIL_443t.webp","JAIL_444":"JAIL_444.webp","JAIL_445":"JAIL_445.webp","JAIL_446":"JAIL_446.webp","JAIL_446hp":"JAIL_446hp.webp","JAIL_447":"JAIL_447.webp","JAIL_447t":"JAIL_447t.webp","JAIL_448":"JAIL_448.webp","JAIL_450":"JAIL_450.webp","JAIL_451":"JAIL_451.webp","JAIL_452":"JAIL_452.webp","JAIL_453":"JAIL_453.webp","JAIL_454":"JAIL_454.webp","JAIL_454t":"JAIL_454t.webp","JAIL_455":"JAIL_455.webp","JAIL_456":"JAIL_456.webp","JAIL_457":"JAIL_457.webp","JAIL_458":"JAIL_458.webp","JAIL_458t1":"JAIL_458t1.webp","JAIL_458t2":"JAIL_458t2.webp","JAIL_458t3":"JAIL_458t3.webp","JAIL_458t4":"JAIL_458t4.webp","JAIL_459":"JAIL_459.webp","JAIL_460":"JAIL_460.webp","JAIL_461":"JAIL_461.webp","JAIL_462":"JAIL_462.webp","JAIL_470":"JAIL_470.webp","JAIL_474":"JAIL_474.webp","JAIL_500":"JAIL_500.webp","JAIL_501":"JAIL_501.webp","JAIL_502":"JAIL_502.webp","JAIL_503":"JAIL_503.webp","JAIL_504":"JAIL_504.webp","JAIL_504t":"JAIL_504t.webp","JAIL_504t2":"JAIL_504t2.webp","JAIL_504t3":"JAIL_504t3.webp","JAIL_504t3p":"JAIL_504t3p.webp","JAIL_504tt01":"JAIL_504tt01.webp","JAIL_504tt04":"JAIL_504tt04.webp","JAIL_504tt07":"JAIL_504tt07.webp","JAIL_504tt20":"JAIL_504tt20.webp","JAIL_507":"JAIL_507.webp","JAIL_509":"JAIL_509.webp","JAIL_510":"JAIL_510.webp","JAIL_511":"JAIL_511.webp","JAIL_511t":"JAIL_511t.webp","JAIL_513":"JAIL_513.webp","JAIL_514":"JAIL_514.webp","JAIL_515":"JAIL_515.webp","JAIL_516":"JAIL_516.webp","JAIL_703":"JAIL_703.webp","JAIL_706":"JAIL_706.webp","JAIL_718":"JAIL_718.webp","JAIL_719":"JAIL_719.webp","JAIL_720":"JAIL_720.webp","JAIL_721":"JAIL_721.webp","JAIL_730":"JAIL_730.webp","JAIL_732":"JAIL_732.webp","JAIL_733":"JAIL_733.webp","JAIL_734":"JAIL_734.webp","JAIL_735":"JAIL_735.webp","JAIL_800":"JAIL_800.webp","JAIL_800hp1":"JAIL_800hp1.webp","JAIL_800hp2":"JAIL_800hp2.webp","JAIL_801":"JAIL_801.webp","JAIL_801t":"JAIL_801t.webp","JAIL_802":"JAIL_802.webp","JAIL_803":"JAIL_803.webp","JAIL_803t":"JAIL_803t.webp","JAIL_805":"JAIL_805.webp","JAIL_805t":"JAIL_805t.webp","JAIL_806":"JAIL_806.webp","JAIL_831":"JAIL_831.webp","JAIL_850":"JAIL_850.webp","JAIL_851":"JAIL_851.webp","JAIL_852":"JAIL_852.webp","JAIL_860":"JAIL_860.webp","JAIL_861":"JAIL_861.webp","JAIL_866":"JAIL_866.webp","JAIL_872":"JAIL_872.webp","JAIL_875":"JAIL_875.webp","JAIL_876":"JAIL_876.webp","JAIL_877":"JAIL_877.webp","JAIL_877t":"JAIL_877t.webp","JAIL_878":"JAIL_878.webp","JAIL_879":"JAIL_879.webp","JAIL_879t":"JAIL_879t.webp","JAIL_880":"JAIL_880.webp","JAIL_881":"JAIL_881.webp","JAIL_881t":"JAIL_881t.webp","JAIL_882":"JAIL_882.webp","JAIL_883":"JAIL_883.webp","JAIL_887":"JAIL_887.webp","JAIL_887t2":"JAIL_887t2.webp","JAIL_887t3":"JAIL_887t3.webp","JAIL_890":"JAIL_890.webp","JAIL_891":"JAIL_891.webp","JAIL_892":"JAIL_892.webp","JAIL_906":"JAIL_906.webp","JAIL_909":"JAIL_909.webp","JAIL_912":"JAIL_912.webp","JAIL_913":"JAIL_913.webp","JAIL_940":"JAIL_940.webp","JAIL_941":"JAIL_941.webp","JAIL_941t":"JAIL_941t.webp","JAIL_942":"JAIL_942.webp","JAIL_974":"JAIL_974.webp","JAIL_986":"JAIL_986.webp","JAIL_987":"JAIL_987.webp","JAIL_997":"JAIL_997.webp","JAIL_998":"JAIL_998.webp","JAIL_EVENT_100":"JAIL_EVENT_100.webp","JAIL_EVENT_101":"JAIL_EVENT_101.webp","JAIL_EVENT_101hp":"JAIL_EVENT_101hp.webp","JAIL_EVENT_102":"JAIL_EVENT_102.webp","JAM_001":"JAM_001.webp","JAM_002":"JAM_002.webp","JAM_003":"JAM_003.webp","JAM_005":"JAM_005.webp","JAM_007":"JAM_007.webp","JAM_010":"JAM_010.webp","JAM_017":"JAM_017.webp","JAM_019":"JAM_019.webp","JAM_021":"JAM_021.webp","JAM_030":"JAM_030.webp","JAM_031":"JAM_031.webp","JAM_036":"JAM_036.webp","KAR_004":"KAR_004.webp","KAR_004a":"KAR_004a.webp","KAR_009":"KAR_009.webp","KAR_029":"KAR_029.webp","KAR_036":"KAR_036.webp","KAR_044":"KAR_044.webp","KAR_044a":"KAR_044a.webp","KAR_061":"KAR_061.webp","KAR_069":"KAR_069.webp","KAR_073":"KAR_073.webp","KAR_075":"KAR_075.webp","KAR_076":"KAR_076.webp","KAR_097":"KAR_097.webp","KAR_097t":"KAR_097t.webp","KAR_114":"KAR_114.webp","KAR_300":"KAR_300.webp","LEG_CS3_031":"LEG_CS3_031.webp","LEG_CS3_032":"LEG_CS3_032.webp","LEG_CS3_033":"LEG_CS3_033.webp","LEG_CS3_034":"LEG_CS3_034.webp","LEG_CS3_036":"LEG_CS3_036.webp","LEG_CS3_037":"LEG_CS3_037.webp","LEG_RLK_071":"LEG_RLK_071.webp","LEG_RLK_079":"LEG_RLK_079.webp","LEG_RLK_224":"LEG_RLK_224.webp","LOEA16_3":"LOEA16_3.webp","LOEA16_4":"LOEA16_4.webp","LOEA16_5":"LOEA16_5.webp","LOEA16_5t":"LOEA16_5t.webp","LOE_002":"LOE_002.webp","LOE_002t":"LOE_002t.webp","LOE_010":"LOE_010.webp","LOE_011":"LOE_011.webp","LOE_018":"LOE_018.webp","LOE_019t":"LOE_019t.webp","LOE_019t2":"LOE_019t2.webp","LOE_021":"LOE_021.webp","LOE_027":"LOE_027.webp","LOE_029":"LOE_029.webp","LOE_061":"LOE_061.webp","LOE_076":"LOE_076.webp","LOE_077":"LOE_077.webp","LOE_079":"LOE_079.webp","LOE_092":"LOE_092.webp","LOE_115a":"LOE_115a.webp","LOE_115b":"LOE_115b.webp","LOE_116":"LOE_116.webp","LOE_119":"LOE_119.webp","LOOT_014":"LOOT_014.webp","LOOT_047":"LOOT_047.webp","LOOT_051":"LOOT_051.webp","LOOT_051t1":"LOOT_051t1.webp","LOOT_051t2":"LOOT_051t2.webp","LOOT_064":"LOOT_064.webp","LOOT_064t1":"LOOT_064t1.webp","LOOT_064t2":"LOOT_064t2.webp","LOOT_077t":"LOOT_077t.webp","LOOT_079":"LOOT_079.webp","LOOT_080":"LOOT_080.webp","LOOT_080t2":"LOOT_080t2.webp","LOOT_080t3":"LOOT_080t3.webp","LOOT_101":"LOOT_101.webp","LOOT_103":"LOOT_103.webp","LOOT_103t1":"LOOT_103t1.webp","LOOT_103t2":"LOOT_103t2.webp","LOOT_104":"LOOT_104.webp","LOOT_106":"LOOT_106.webp","LOOT_106t":"LOOT_106t.webp","LOOT_117":"LOOT_117.webp","LOOT_122":"LOOT_122.webp","LOOT_125":"LOOT_125.webp","LOOT_154":"LOOT_154.webp","LOOT_165":"LOOT_165.webp","LOOT_167":"LOOT_167.webp","LOOT_172":"LOOT_172.webp","LOOT_204":"LOOT_204.webp","LOOT_210":"LOOT_210.webp","LOOT_214":"LOOT_214.webp","LOOT_216":"LOOT_216.webp","LOOT_218":"LOOT_218.webp","LOOT_231":"LOOT_231.webp","LOOT_258":"LOOT_258.webp","LOOT_309":"LOOT_309.webp","LOOT_315":"LOOT_315.webp","LOOT_329":"LOOT_329.webp","LOOT_358":"LOOT_358.webp","LOOT_373":"LOOT_373.webp","LOOT_415":"LOOT_415.webp","LOOT_415t1":"LOOT_415t1.webp","LOOT_415t1t":"LOOT_415t1t.webp","LOOT_415t2":"LOOT_415t2.webp","LOOT_415t2t":"LOOT_415t2t.webp","LOOT_415t3":"LOOT_415t3.webp","LOOT_415t3t":"LOOT_415t3t.webp","LOOT_415t4":"LOOT_415t4.webp","LOOT_415t4t":"LOOT_415t4t.webp","LOOT_415t5":"LOOT_415t5.webp","LOOT_415t5t":"LOOT_415t5t.webp","LOOT_415t6":"LOOT_415t6.webp","LOOT_504":"LOOT_504.webp","LOOT_511":"LOOT_511.webp","LOOT_516":"LOOT_516.webp","LOOT_517":"LOOT_517.webp","LOOT_519":"LOOT_519.webp","LOOT_521":"LOOT_521.webp","LOOT_535":"LOOT_535.webp","LOOT_535t":"LOOT_535t.webp","LOOT_538":"LOOT_538.webp","LOOT_541":"LOOT_541.webp","LOOT_541t":"LOOT_541t.webp","MAW_006":"MAW_006.webp","MAW_010":"MAW_010.webp","MAW_013":"MAW_013.webp","MAW_018":"MAW_018.webp","MAW_024":"MAW_024.webp","MAW_034":"MAW_034.webp","MEND_040":"MEND_040.webp","MEND_041":"MEND_041.webp","MEND_042":"MEND_042.webp","MEND_043":"MEND_043.webp","MEND_044":"MEND_044.webp","MEND_045":"MEND_045.webp","MEND_046":"MEND_046.webp","MEND_046t":"MEND_046t.webp","MEND_100":"MEND_100.webp","MEND_100t":"MEND_100t.webp","MEND_300":"MEND_300.webp","MEND_301":"MEND_301.webp","MEND_302":"MEND_302.webp","MEND_303":"MEND_303.webp","MEND_304":"MEND_304.webp","MEND_305":"MEND_305.webp","MEND_307":"MEND_307.webp","MEND_500":"MEND_500.webp","MEND_501":"MEND_501.webp","MEND_502":"MEND_502.webp","MEND_503":"MEND_503.webp","MEND_504":"MEND_504.webp","MEND_505":"MEND_505.webp","MEND_505t":"MEND_505t.webp","MEND_505t2":"MEND_505t2.webp","MEND_505t3":"MEND_505t3.webp","MEND_506":"MEND_506.webp","MEND_800":"MEND_800.webp","MEND_801":"MEND_801.webp","MEND_802":"MEND_802.webp","MEND_803":"MEND_803.webp","MEND_804":"MEND_804.webp","MEND_805":"MEND_805.webp","MEND_900":"MEND_900.webp","MIS_026":"MIS_026.webp","MIS_105":"MIS_105.webp","MIS_107":"MIS_107.webp","MIS_301":"MIS_301.webp","MIS_301t":"MIS_301t.webp","MIS_302":"MIS_302.webp","MIS_307":"MIS_307.webp","MIS_307t":"MIS_307t.webp","MIS_307t1":"MIS_307t1.webp","MIS_710":"MIS_710.webp","MIS_712":"MIS_712.webp","MIS_918":"MIS_918.webp","MIS_918t":"MIS_918t.webp","Mekka1":"Mekka1.webp","Mekka2":"Mekka2.webp","Mekka3":"Mekka3.webp","Mekka4":"Mekka4.webp","Mekka4t":"Mekka4t.webp","NEW1_007":"NEW1_007.webp","NEW1_007a":"NEW1_007a.webp","NEW1_007b":"NEW1_007b.webp","NEW1_009":"NEW1_009.webp","NEW1_010":"NEW1_010.webp","NEW1_012":"NEW1_012.webp","NEW1_017":"NEW1_017.webp","NEW1_023":"NEW1_023.webp","NEW1_024":"NEW1_024.webp","NEW1_025":"NEW1_025.webp","NEW1_029":"NEW1_029.webp","NEW1_030":"NEW1_030.webp","NEW1_032":"NEW1_032.webp","NEW1_033":"NEW1_033.webp","NEW1_034":"NEW1_034.webp","NEW1_038":"NEW1_038.webp","NEW1_040":"NEW1_040.webp","NEW1_040t":"NEW1_040t.webp","NX2_001":"NX2_001.webp","NX2_006":"NX2_006.webp","NX2_006t":"NX2_006t.webp","NX2_011":"NX2_011.webp","NX2_011t":"NX2_011t.webp","NX2_013":"NX2_013.webp","NX2_013t":"NX2_013t.webp","NX2_014":"NX2_014.webp","NX2_022":"NX2_022.webp","NX2_023":"NX2_023.webp","NX2_024":"NX2_024.webp","NX2_033":"NX2_033.webp","NX2_037":"NX2_037.webp","NX2_037t":"NX2_037t.webp","NX2_037t2":"NX2_037t2.webp","NX2_050":"NX2_050.webp","OG_006":"OG_006.webp","OG_006a":"OG_006a.webp","OG_006b":"OG_006b.webp","OG_023":"OG_023.webp","OG_027":"OG_027.webp","OG_031a":"OG_031a.webp","OG_042":"OG_042.webp","OG_044":"OG_044.webp","OG_045":"OG_045.webp","OG_051":"OG_051.webp","OG_058":"OG_058.webp","OG_070":"OG_070.webp","OG_080":"OG_080.webp","OG_080b":"OG_080b.webp","OG_080c":"OG_080c.webp","OG_080d":"OG_080d.webp","OG_080e":"OG_080e.webp","OG_080f":"OG_080f.webp","OG_081":"OG_081.webp","OG_086":"OG_086.webp","OG_090":"OG_090.webp","OG_120":"OG_120.webp","OG_122":"OG_122.webp","OG_123":"OG_123.webp","OG_133":"OG_133.webp","OG_134":"OG_134.webp","OG_141":"OG_141.webp","OG_145":"OG_145.webp","OG_147":"OG_147.webp","OG_151":"OG_151.webp","OG_158":"OG_158.webp","OG_179":"OG_179.webp","OG_195":"OG_195.webp","OG_195a":"OG_195a.webp","OG_195b":"OG_195b.webp","OG_195c":"OG_195c.webp","OG_206":"OG_206.webp","OG_209":"OG_209.webp","OG_220":"OG_220.webp","OG_221":"OG_221.webp","OG_229":"OG_229.webp","OG_234":"OG_234.webp","OG_241":"OG_241.webp","OG_241a":"OG_241a.webp","OG_300":"OG_300.webp","OG_309":"OG_309.webp","OG_312":"OG_312.webp","OG_316":"OG_316.webp","OG_317":"OG_317.webp","OG_318":"OG_318.webp","OG_318t":"OG_318t.webp","OG_325":"OG_325.webp","OG_326":"OG_326.webp","OG_330":"OG_330.webp","OG_338":"OG_338.webp","OG_340":"OG_340.webp","ONY_001t":"ONY_001t.webp","ONY_004":"ONY_004.webp","ONY_006":"ONY_006.webp","ONY_007":"ONY_007.webp","ONY_018":"ONY_018.webp","ONY_021":"ONY_021.webp","ONY_029":"ONY_029.webp","PART_001":"PART_001.webp","PART_002":"PART_002.webp","PART_003":"PART_003.webp","PART_004":"PART_004.webp","PART_005":"PART_005.webp","PART_006":"PART_006.webp","PART_007":"PART_007.webp","REV_000":"REV_000.webp","REV_002":"REV_002.webp","REV_019":"REV_019.webp","REV_019t":"REV_019t.webp","REV_021":"REV_021.webp","REV_023":"REV_023.webp","REV_238":"REV_238.webp","REV_242":"REV_242.webp","REV_307":"REV_307.webp","REV_311":"REV_311.webp","REV_311t":"REV_311t.webp","REV_311t2":"REV_311t2.webp","REV_313":"REV_313.webp","REV_314":"REV_314.webp","REV_314t":"REV_314t.webp","REV_319":"REV_319.webp","REV_336":"REV_336.webp","REV_336t2":"REV_336t2.webp","REV_336t3":"REV_336t3.webp","REV_336t4":"REV_336t4.webp","REV_338":"REV_338.webp","REV_350t":"REV_350t.webp","REV_356":"REV_356.webp","REV_360t":"REV_360t.webp","REV_360t1":"REV_360t1.webp","REV_360t2":"REV_360t2.webp","REV_360t4":"REV_360t4.webp","REV_361":"REV_361.webp","REV_363":"REV_363.webp","REV_365":"REV_365.webp","REV_375t":"REV_375t.webp","REV_378":"REV_378.webp","REV_504":"REV_504.webp","REV_505":"REV_505.webp","REV_510":"REV_510.webp","REV_516":"REV_516.webp","REV_601":"REV_601.webp","REV_601t":"REV_601t.webp","REV_825":"REV_825.webp","REV_827":"REV_827.webp","REV_827t":"REV_827t.webp","REV_828":"REV_828.webp","REV_828t":"REV_828t.webp","REV_839":"REV_839.webp","REV_840":"REV_840.webp","REV_845":"REV_845.webp","REV_906":"REV_906.webp","REV_906t":"REV_906t.webp","REV_921":"REV_921.webp","REV_924":"REV_924.webp","REV_946":"REV_946.webp","REV_952":"REV_952.webp","REV_956":"REV_956.webp","REV_956t":"REV_956t.webp","REV_957":"REV_957.webp","REV_957t":"REV_957t.webp","RLK_008t":"RLK_008t.webp","RLK_024":"RLK_024.webp","RLK_025":"RLK_025.webp","RLK_048":"RLK_048.webp","RLK_051":"RLK_051.webp","RLK_060":"RLK_060.webp","RLK_061":"RLK_061.webp","RLK_061t":"RLK_061t.webp","RLK_063t":"RLK_063t.webp","RLK_067":"RLK_067.webp","RLK_110":"RLK_110.webp","RLK_118t3":"RLK_118t3.webp","RLK_121":"RLK_121.webp","RLK_207":"RLK_207.webp","RLK_223":"RLK_223.webp","RLK_503":"RLK_503.webp","RLK_511":"RLK_511.webp","RLK_518":"RLK_518.webp","RLK_538":"RLK_538.webp","RLK_539":"RLK_539.webp","RLK_541":"RLK_541.webp","RLK_544":"RLK_544.webp","RLK_544t":"RLK_544t.webp","RLK_546":"RLK_546.webp","RLK_548":"RLK_548.webp","RLK_550":"RLK_550.webp","RLK_568":"RLK_568.webp","RLK_570t1":"RLK_570t1.webp","RLK_570t1t1":"RLK_570t1t1.webp","RLK_570t1t2":"RLK_570t1t2.webp","RLK_570t1t3":"RLK_570t1t3.webp","RLK_570t1t4":"RLK_570t1t4.webp","RLK_570t2":"RLK_570t2.webp","RLK_570t2t1":"RLK_570t2t1.webp","RLK_570t2t2":"RLK_570t2t2.webp","RLK_570t3":"RLK_570t3.webp","RLK_570t3t":"RLK_570t3t.webp","RLK_570t4":"RLK_570t4.webp","RLK_570t4t1":"RLK_570t4t1.webp","RLK_570t4t2":"RLK_570t4t2.webp","RLK_570t4t3":"RLK_570t4t3.webp","RLK_570t5":"RLK_570t5.webp","RLK_570tt1":"RLK_570tt1.webp","RLK_570tt2":"RLK_570tt2.webp","RLK_570tt3":"RLK_570tt3.webp","RLK_570tt4":"RLK_570tt4.webp","RLK_570tt5":"RLK_570tt5.webp","RLK_572":"RLK_572.webp","RLK_590":"RLK_590.webp","RLK_592":"RLK_592.webp","RLK_593":"RLK_593.webp","RLK_608":"RLK_608.webp","RLK_609":"RLK_609.webp","RLK_650":"RLK_650.webp","RLK_650t":"RLK_650t.webp","RLK_650t2":"RLK_650t2.webp","RLK_655":"RLK_655.webp","RLK_657":"RLK_657.webp","RLK_658":"RLK_658.webp","RLK_706":"RLK_706.webp","RLK_707":"RLK_707.webp","RLK_708":"RLK_708.webp","RLK_709":"RLK_709.webp","RLK_713":"RLK_713.webp","RLK_720":"RLK_720.webp","RLK_804":"RLK_804.webp","RLK_814":"RLK_814.webp","RLK_817":"RLK_817.webp","RLK_818":"RLK_818.webp","RLK_819":"RLK_819.webp","RLK_819t":"RLK_819t.webp","RLK_820":"RLK_820.webp","RLK_821":"RLK_821.webp","RLK_824":"RLK_824.webp","RLK_832":"RLK_832.webp","RLK_833":"RLK_833.webp","RLK_833t":"RLK_833t.webp","RLK_843":"RLK_843.webp","RLK_912":"RLK_912.webp","RLK_921":"RLK_921.webp","RLK_924":"RLK_924.webp","RLK_957":"RLK_957.webp","RLK_958":"RLK_958.webp","SCH_133":"SCH_133.webp","SCH_135":"SCH_135.webp","SCH_137":"SCH_137.webp","SCH_141":"SCH_141.webp","SCH_181":"SCH_181.webp","SCH_182":"SCH_182.webp","SCH_231":"SCH_231.webp","SCH_235":"SCH_235.webp","SCH_242":"SCH_242.webp","SCH_248":"SCH_248.webp","SCH_270":"SCH_270.webp","SCH_273":"SCH_273.webp","SCH_307t":"SCH_307t.webp","SCH_310":"SCH_310.webp","SCH_311":"SCH_311.webp","SCH_312":"SCH_312.webp","SCH_333":"SCH_333.webp","SCH_348":"SCH_348.webp","SCH_350":"SCH_350.webp","SCH_352":"SCH_352.webp","SCH_353":"SCH_353.webp","SCH_400":"SCH_400.webp","SCH_425":"SCH_425.webp","SCH_426":"SCH_426.webp","SCH_426t":"SCH_426t.webp","SCH_427":"SCH_427.webp","SCH_428":"SCH_428.webp","SCH_509":"SCH_509.webp","SCH_526":"SCH_526.webp","SCH_535":"SCH_535.webp","SCH_538":"SCH_538.webp","SCH_539":"SCH_539.webp","SCH_605":"SCH_605.webp","SCH_607":"SCH_607.webp","SCH_607a":"SCH_607a.webp","SCH_607b":"SCH_607b.webp","SCH_609":"SCH_609.webp","SCH_610":"SCH_610.webp","SCH_612":"SCH_612.webp","SCH_612a":"SCH_612a.webp","SCH_612b":"SCH_612b.webp","SCH_612t":"SCH_612t.webp","SCH_614":"SCH_614.webp","SCH_700":"SCH_700.webp","SCH_706":"SCH_706.webp","SCH_711":"SCH_711.webp","SCH_717":"SCH_717.webp","SC_010":"SC_010.webp","SC_400":"SC_400.webp","SC_400p":"SC_400p.webp","SC_401":"SC_401.webp","SC_403":"SC_403.webp","SC_403a":"SC_403a.webp","SC_403b":"SC_403b.webp","SC_403c":"SC_403c.webp","SC_403d":"SC_403d.webp","SC_403f":"SC_403f.webp","SC_403t":"SC_403t.webp","SC_404":"SC_404.webp","SC_405":"SC_405.webp","SC_406":"SC_406.webp","SC_407":"SC_407.webp","SC_409":"SC_409.webp","SC_410":"SC_410.webp","SC_411":"SC_411.webp","SC_412":"SC_412.webp","SC_412t":"SC_412t.webp","SC_750":"SC_750.webp","SC_751t":"SC_751t.webp","SC_753":"SC_753.webp","SC_755":"SC_755.webp","SC_757":"SC_757.webp","SC_759":"SC_759.webp","SC_760":"SC_760.webp","SC_761":"SC_761.webp","SC_999t":"SC_999t.webp","SW_024":"SW_024.webp","SW_035":"SW_035.webp","SW_044":"SW_044.webp","SW_047":"SW_047.webp","SW_062":"SW_062.webp","SW_067":"SW_067.webp","SW_068":"SW_068.webp","SW_075":"SW_075.webp","SW_075t":"SW_075t.webp","SW_078":"SW_078.webp","SW_080":"SW_080.webp","SW_081":"SW_081.webp","SW_094":"SW_094.webp","SW_107":"SW_107.webp","SW_108":"SW_108.webp","SW_108t":"SW_108t.webp","SW_110":"SW_110.webp","SW_115":"SW_115.webp","SW_319":"SW_319.webp","SW_422":"SW_422.webp","SW_422a":"SW_422a.webp","SW_422b":"SW_422b.webp","SW_422t":"SW_422t.webp","SW_428":"SW_428.webp","SW_428t":"SW_428t.webp","SW_428t2":"SW_428t2.webp","SW_428t4":"SW_428t4.webp","SW_429t":"SW_429t.webp","SW_437":"SW_437.webp","SW_439":"SW_439.webp","SW_439t":"SW_439t.webp","SW_439t2":"SW_439t2.webp","SW_450":"SW_450.webp","SW_450t":"SW_450t.webp","SW_450t2":"SW_450t2.webp","SW_450t4":"SW_450t4.webp","SW_451":"SW_451.webp","SW_462":"SW_462.webp","TID_001":"TID_001.webp","TID_003":"TID_003.webp","TID_005":"TID_005.webp","TID_005t":"TID_005t.webp","TID_075":"TID_075.webp","TID_078":"TID_078.webp","TID_099":"TID_099.webp","TID_700":"TID_700.webp","TID_703":"TID_703.webp","TID_708":"TID_708.webp","TID_708t":"TID_708t.webp","TID_710":"TID_710.webp","TID_711":"TID_711.webp","TID_711t":"TID_711t.webp","TID_711t2":"TID_711t2.webp","TID_711t3":"TID_711t3.webp","TID_711t4":"TID_711t4.webp","TID_711t5":"TID_711t5.webp","TID_711t6":"TID_711t6.webp","TID_712":"TID_712.webp","TID_712t":"TID_712t.webp","TID_712t2":"TID_712t2.webp","TID_713":"TID_713.webp","TIME_000":"TIME_000.webp","TIME_001":"TIME_001.webp","TIME_002":"TIME_002.webp","TIME_003":"TIME_003.webp","TIME_004":"TIME_004.webp","TIME_005":"TIME_005.webp","TIME_005t1":"TIME_005t1.webp","TIME_005t2":"TIME_005t2.webp","TIME_005t3":"TIME_005t3.webp","TIME_005t4":"TIME_005t4.webp","TIME_005t5":"TIME_005t5.webp","TIME_005t6":"TIME_005t6.webp","TIME_005t7":"TIME_005t7.webp","TIME_005t8":"TIME_005t8.webp","TIME_005t9":"TIME_005t9.webp","TIME_005t9t":"TIME_005t9t.webp","TIME_006":"TIME_006.webp","TIME_006t1":"TIME_006t1.webp","TIME_008":"TIME_008.webp","TIME_009":"TIME_009.webp","TIME_009t1":"TIME_009t1.webp","TIME_009t2":"TIME_009t2.webp","TIME_013":"TIME_013.webp","TIME_014":"TIME_014.webp","TIME_015":"TIME_015.webp","TIME_016":"TIME_016.webp","TIME_017":"TIME_017.webp","TIME_018":"TIME_018.webp","TIME_019":"TIME_019.webp","TIME_020":"TIME_020.webp","TIME_020t1":"TIME_020t1.webp","TIME_020t2":"TIME_020t2.webp","TIME_020t2t":"TIME_020t2t.webp","TIME_020t3":"TIME_020t3.webp","TIME_020t3t":"TIME_020t3t.webp","TIME_020t4":"TIME_020t4.webp","TIME_020t4t":"TIME_020t4t.webp","TIME_020t5":"TIME_020t5.webp","TIME_020t5t":"TIME_020t5t.webp","TIME_021":"TIME_021.webp","TIME_022":"TIME_022.webp","TIME_023":"TIME_023.webp","TIME_024":"TIME_024.webp","TIME_025":"TIME_025.webp","TIME_025t":"TIME_025t.webp","TIME_026":"TIME_026.webp","TIME_027":"TIME_027.webp","TIME_028":"TIME_028.webp","TIME_029":"TIME_029.webp","TIME_030":"TIME_030.webp","TIME_031":"TIME_031.webp","TIME_032":"TIME_032.webp","TIME_033":"TIME_033.webp","TIME_034":"TIME_034.webp","TIME_035":"TIME_035.webp","TIME_036":"TIME_036.webp","TIME_037":"TIME_037.webp","TIME_038":"TIME_038.webp","TIME_039":"TIME_039.webp","TIME_040":"TIME_040.webp","TIME_041":"TIME_041.webp","TIME_042":"TIME_042.webp","TIME_042t":"TIME_042t.webp","TIME_043":"TIME_043.webp","TIME_044":"TIME_044.webp","TIME_044t1":"TIME_044t1.webp","TIME_044t2":"TIME_044t2.webp","TIME_045":"TIME_045.webp","TIME_046":"TIME_046.webp","TIME_047":"TIME_047.webp","TIME_048":"TIME_048.webp","TIME_049":"TIME_049.webp","TIME_050":"TIME_050.webp","TIME_051":"TIME_051.webp","TIME_052":"TIME_052.webp","TIME_053":"TIME_053.webp","TIME_054":"TIME_054.webp","TIME_055":"TIME_055.webp","TIME_056":"TIME_056.webp","TIME_057":"TIME_057.webp","TIME_058":"TIME_058.webp","TIME_059":"TIME_059.webp","TIME_060":"TIME_060.webp","TIME_061":"TIME_061.webp","TIME_062":"TIME_062.webp","TIME_063":"TIME_063.webp","TIME_064":"TIME_064.webp","TIME_100":"TIME_100.webp","TIME_101":"TIME_101.webp","TIME_102":"TIME_102.webp","TIME_103":"TIME_103.webp","TIME_209":"TIME_209.webp","TIME_209t":"TIME_209t.webp","TIME_209t2":"TIME_209t2.webp","TIME_211":"TIME_211.webp","TIME_211a":"TIME_211a.webp","TIME_211b":"TIME_211b.webp","TIME_211t1":"TIME_211t1.webp","TIME_211t1t":"TIME_211t1t.webp","TIME_211t2":"TIME_211t2.webp","TIME_211t2t":"TIME_211t2t.webp","TIME_212":"TIME_212.webp","TIME_213":"TIME_213.webp","TIME_214":"TIME_214.webp","TIME_215":"TIME_215.webp","TIME_216":"TIME_216.webp","TIME_217":"TIME_217.webp","TIME_218":"TIME_218.webp","TIME_427":"TIME_427.webp","TIME_428":"TIME_428.webp","TIME_429":"TIME_429.webp","TIME_431":"TIME_431.webp","TIME_432":"TIME_432.webp","TIME_433":"TIME_433.webp","TIME_434":"TIME_434.webp","TIME_434t":"TIME_434t.webp","TIME_435":"TIME_435.webp","TIME_436":"TIME_436.webp","TIME_436t1":"TIME_436t1.webp","TIME_436t2":"TIME_436t2.webp","TIME_441":"TIME_441.webp","TIME_442":"TIME_442.webp","TIME_443":"TIME_443.webp","TIME_443t":"TIME_443t.webp","TIME_443t2":"TIME_443t2.webp","TIME_444":"TIME_444.webp","TIME_446":"TIME_446.webp","TIME_447":"TIME_447.webp","TIME_448":"TIME_448.webp","TIME_449":"TIME_449.webp","TIME_600":"TIME_600.webp","TIME_601":"TIME_601.webp","TIME_602":"TIME_602.webp","TIME_603":"TIME_603.webp","TIME_605":"TIME_605.webp","TIME_606":"TIME_606.webp","TIME_609":"TIME_609.webp","TIME_609t1":"TIME_609t1.webp","TIME_609t2":"TIME_609t2.webp","TIME_610":"TIME_610.webp","TIME_610t2":"TIME_610t2.webp","TIME_611":"TIME_611.webp","TIME_612":"TIME_612.webp","TIME_613":"TIME_613.webp","TIME_614":"TIME_614.webp","TIME_615":"TIME_615.webp","TIME_616":"TIME_616.webp","TIME_617":"TIME_617.webp","TIME_618":"TIME_618.webp","TIME_619":"TIME_619.webp","TIME_619t":"TIME_619t.webp","TIME_619t2":"TIME_619t2.webp","TIME_619t3":"TIME_619t3.webp","TIME_619t4":"TIME_619t4.webp","TIME_619t5":"TIME_619t5.webp","TIME_620":"TIME_620.webp","TIME_700":"TIME_700.webp","TIME_700t":"TIME_700t.webp","TIME_701":"TIME_701.webp","TIME_702":"TIME_702.webp","TIME_703":"TIME_703.webp","TIME_704":"TIME_704.webp","TIME_704t":"TIME_704t.webp","TIME_705":"TIME_705.webp","TIME_706":"TIME_706.webp","TIME_707":"TIME_707.webp","TIME_710":"TIME_710.webp","TIME_711":"TIME_711.webp","TIME_712":"TIME_712.webp","TIME_713":"TIME_713.webp","TIME_713t":"TIME_713t.webp","TIME_714":"TIME_714.webp","TIME_715":"TIME_715.webp","TIME_716":"TIME_716.webp","TIME_720":"TIME_720.webp","TIME_730":"TIME_730.webp","TIME_750":"TIME_750.webp","TIME_770":"TIME_770.webp","TIME_810":"TIME_810.webp","TIME_810t1":"TIME_810t1.webp","TIME_810t2":"TIME_810t2.webp","TIME_850":"TIME_850.webp","TIME_850t":"TIME_850t.webp","TIME_850t1":"TIME_850t1.webp","TIME_852":"TIME_852.webp","TIME_852t1":"TIME_852t1.webp","TIME_852t3":"TIME_852t3.webp","TIME_855":"TIME_855.webp","TIME_856":"TIME_856.webp","TIME_857":"TIME_857.webp","TIME_858":"TIME_858.webp","TIME_859":"TIME_859.webp","TIME_860":"TIME_860.webp","TIME_861":"TIME_861.webp","TIME_870":"TIME_870.webp","TIME_870t":"TIME_870t.webp","TIME_871":"TIME_871.webp","TIME_872":"TIME_872.webp","TIME_873":"TIME_873.webp","TIME_873t":"TIME_873t.webp","TIME_875":"TIME_875.webp","TIME_875t":"TIME_875t.webp","TIME_875t1":"TIME_875t1.webp","TIME_876":"TIME_876.webp","TIME_890":"TIME_890.webp","TIME_890t":"TIME_890t.webp","TIME_890t2":"TIME_890t2.webp","TIME_EVENT_300":"TIME_EVENT_300.webp","TIME_EVENT_301":"TIME_EVENT_301.webp","TIME_EVENT_997":"TIME_EVENT_997.webp","TIME_EVENT_998":"TIME_EVENT_998.webp","TIME_EVENT_999":"TIME_EVENT_999.webp","TIME_EVENT_999t":"TIME_EVENT_999t.webp","TLC_100":"TLC_100.webp","TLC_100t1":"TLC_100t1.webp","TLC_100t11":"TLC_100t11.webp","TLC_100t12":"TLC_100t12.webp","TLC_100t13":"TLC_100t13.webp","TLC_100t14":"TLC_100t14.webp","TLC_100t15":"TLC_100t15.webp","TLC_100t16":"TLC_100t16.webp","TLC_100t2":"TLC_100t2.webp","TLC_100t21":"TLC_100t21.webp","TLC_100t22":"TLC_100t22.webp","TLC_100t23":"TLC_100t23.webp","TLC_100t24":"TLC_100t24.webp","TLC_100t25":"TLC_100t25.webp","TLC_100t26":"TLC_100t26.webp","TLC_100t27":"TLC_100t27.webp","TLC_100t3":"TLC_100t3.webp","TLC_100t31":"TLC_100t31.webp","TLC_100t32":"TLC_100t32.webp","TLC_100t33":"TLC_100t33.webp","TLC_100t34":"TLC_100t34.webp","TLC_100t35":"TLC_100t35.webp","TLC_100t36":"TLC_100t36.webp","TLC_100t37":"TLC_100t37.webp","TLC_101":"TLC_101.webp","TLC_101t":"TLC_101t.webp","TLC_102":"TLC_102.webp","TLC_106":"TLC_106.webp","TLC_107":"TLC_107.webp","TLC_109":"TLC_109.webp","TLC_110":"TLC_110.webp","TLC_220":"TLC_220.webp","TLC_221":"TLC_221.webp","TLC_222":"TLC_222.webp","TLC_223":"TLC_223.webp","TLC_224":"TLC_224.webp","TLC_225":"TLC_225.webp","TLC_226":"TLC_226.webp","TLC_227":"TLC_227.webp","TLC_228":"TLC_228.webp","TLC_229":"TLC_229.webp","TLC_229t14":"TLC_229t14.webp","TLC_230":"TLC_230.webp","TLC_230t":"TLC_230t.webp","TLC_231":"TLC_231.webp","TLC_232":"TLC_232.webp","TLC_233":"TLC_233.webp","TLC_234":"TLC_234.webp","TLC_234t":"TLC_234t.webp","TLC_235":"TLC_235.webp","TLC_236":"TLC_236.webp","TLC_237":"TLC_237.webp","TLC_237t":"TLC_237t.webp","TLC_239":"TLC_239.webp","TLC_239t":"TLC_239t.webp","TLC_240":"TLC_240.webp","TLC_240t":"TLC_240t.webp","TLC_241":"TLC_241.webp","TLC_241t":"TLC_241t.webp","TLC_242":"TLC_242.webp","TLC_243":"TLC_243.webp","TLC_244":"TLC_244.webp","TLC_245":"TLC_245.webp","TLC_246":"TLC_246.webp","TLC_247":"TLC_247.webp","TLC_248":"TLC_248.webp","TLC_249":"TLC_249.webp","TLC_250":"TLC_250.webp","TLC_251":"TLC_251.webp","TLC_252":"TLC_252.webp","TLC_253":"TLC_253.webp","TLC_254":"TLC_254.webp","TLC_255":"TLC_255.webp","TLC_256":"TLC_256.webp","TLC_257":"TLC_257.webp","TLC_334":"TLC_334.webp","TLC_364":"TLC_364.webp","TLC_365":"TLC_365.webp","TLC_366":"TLC_366.webp","TLC_401":"TLC_401.webp","TLC_426":"TLC_426.webp","TLC_426t":"TLC_426t.webp","TLC_427":"TLC_427.webp","TLC_428":"TLC_428.webp","TLC_429":"TLC_429.webp","TLC_429t":"TLC_429t.webp","TLC_430":"TLC_430.webp","TLC_432":"TLC_432.webp","TLC_433":"TLC_433.webp","TLC_433t":"TLC_433t.webp","TLC_433t2":"TLC_433t2.webp","TLC_434":"TLC_434.webp","TLC_435":"TLC_435.webp","TLC_436":"TLC_436.webp","TLC_438":"TLC_438.webp","TLC_439":"TLC_439.webp","TLC_440":"TLC_440.webp","TLC_441":"TLC_441.webp","TLC_442":"TLC_442.webp","TLC_443":"TLC_443.webp","TLC_443t":"TLC_443t.webp","TLC_444":"TLC_444.webp","TLC_446":"TLC_446.webp","TLC_446t":"TLC_446t.webp","TLC_446t1":"TLC_446t1.webp","TLC_446t2":"TLC_446t2.webp","TLC_446t3":"TLC_446t3.webp","TLC_446t4":"TLC_446t4.webp","TLC_447":"TLC_447.webp","TLC_449":"TLC_449.webp","TLC_450":"TLC_450.webp","TLC_451":"TLC_451.webp","TLC_452":"TLC_452.webp","TLC_452t1":"TLC_452t1.webp","TLC_452t13":"TLC_452t13.webp","TLC_452t14":"TLC_452t14.webp","TLC_452t15":"TLC_452t15.webp","TLC_452t16":"TLC_452t16.webp","TLC_452t17":"TLC_452t17.webp","TLC_452t18":"TLC_452t18.webp","TLC_452t19":"TLC_452t19.webp","TLC_452t2":"TLC_452t2.webp","TLC_452t20":"TLC_452t20.webp","TLC_452t21":"TLC_452t21.webp","TLC_452t22":"TLC_452t22.webp","TLC_452t23":"TLC_452t23.webp","TLC_452t24":"TLC_452t24.webp","TLC_452t26":"TLC_452t26.webp","TLC_452t27":"TLC_452t27.webp","TLC_452t28":"TLC_452t28.webp","TLC_452t29":"TLC_452t29.webp","TLC_452t3":"TLC_452t3.webp","TLC_452t30":"TLC_452t30.webp","TLC_452t31":"TLC_452t31.webp","TLC_452t32":"TLC_452t32.webp","TLC_452t33":"TLC_452t33.webp","TLC_452t34":"TLC_452t34.webp","TLC_452t35":"TLC_452t35.webp","TLC_452t4":"TLC_452t4.webp","TLC_452t5":"TLC_452t5.webp","TLC_452t6":"TLC_452t6.webp","TLC_452t7":"TLC_452t7.webp","TLC_452t8":"TLC_452t8.webp","TLC_452t9":"TLC_452t9.webp","TLC_454":"TLC_454.webp","TLC_460":"TLC_460.webp","TLC_460t":"TLC_460t.webp","TLC_461":"TLC_461.webp","TLC_462":"TLC_462.webp","TLC_463":"TLC_463.webp","TLC_464":"TLC_464.webp","TLC_465":"TLC_465.webp","TLC_466":"TLC_466.webp","TLC_467":"TLC_467.webp","TLC_468":"TLC_468.webp","TLC_468t1":"TLC_468t1.webp","TLC_468t2":"TLC_468t2.webp","TLC_469":"TLC_469.webp","TLC_477":"TLC_477.webp","TLC_478":"TLC_478.webp","TLC_479":"TLC_479.webp","TLC_480":"TLC_480.webp","TLC_482":"TLC_482.webp","TLC_483":"TLC_483.webp","TLC_513":"TLC_513.webp","TLC_513hp":"TLC_513hp.webp","TLC_513t":"TLC_513t.webp","TLC_513t2":"TLC_513t2.webp","TLC_514":"TLC_514.webp","TLC_515":"TLC_515.webp","TLC_516":"TLC_516.webp","TLC_517":"TLC_517.webp","TLC_518":"TLC_518.webp","TLC_519":"TLC_519.webp","TLC_519t":"TLC_519t.webp","TLC_520":"TLC_520.webp","TLC_521":"TLC_521.webp","TLC_522":"TLC_522.webp","TLC_600":"TLC_600.webp","TLC_601":"TLC_601.webp","TLC_602":"TLC_602.webp","TLC_602t":"TLC_602t.webp","TLC_603":"TLC_603.webp","TLC_605":"TLC_605.webp","TLC_606":"TLC_606.webp","TLC_620":"TLC_620.webp","TLC_621":"TLC_621.webp","TLC_622":"TLC_622.webp","TLC_622t":"TLC_622t.webp","TLC_623":"TLC_623.webp","TLC_624":"TLC_624.webp","TLC_630":"TLC_630.webp","TLC_630t":"TLC_630t.webp","TLC_631":"TLC_631.webp","TLC_631t":"TLC_631t.webp","TLC_632":"TLC_632.webp","TLC_632t":"TLC_632t.webp","TLC_632t2":"TLC_632t2.webp","TLC_633":"TLC_633.webp","TLC_810":"TLC_810.webp","TLC_811":"TLC_811.webp","TLC_813":"TLC_813.webp","TLC_814":"TLC_814.webp","TLC_815":"TLC_815.webp","TLC_816":"TLC_816.webp","TLC_817":"TLC_817.webp","TLC_817t":"TLC_817t.webp","TLC_817t2":"TLC_817t2.webp","TLC_817t3":"TLC_817t3.webp","TLC_817t4":"TLC_817t4.webp","TLC_817t5":"TLC_817t5.webp","TLC_818":"TLC_818.webp","TLC_819":"TLC_819.webp","TLC_820":"TLC_820.webp","TLC_821":"TLC_821.webp","TLC_822":"TLC_822.webp","TLC_823":"TLC_823.webp","TLC_824":"TLC_824.webp","TLC_825":"TLC_825.webp","TLC_826":"TLC_826.webp","TLC_827":"TLC_827.webp","TLC_828":"TLC_828.webp","TLC_829":"TLC_829.webp","TLC_829t":"TLC_829t.webp","TLC_830":"TLC_830.webp","TLC_830t":"TLC_830t.webp","TLC_831":"TLC_831.webp","TLC_831t":"TLC_831t.webp","TLC_833":"TLC_833.webp","TLC_835":"TLC_835.webp","TLC_836":"TLC_836.webp","TLC_840":"TLC_840.webp","TLC_841":"TLC_841.webp","TLC_841t":"TLC_841t.webp","TLC_888":"TLC_888.webp","TLC_900":"TLC_900.webp","TLC_901":"TLC_901.webp","TLC_902":"TLC_902.webp","TLC_903":"TLC_903.webp","TLC_903t":"TLC_903t.webp","TLC_987":"TLC_987.webp","TLC_EVENT_400":"TLC_EVENT_400.webp","TLC_EVENT_402":"TLC_EVENT_402.webp","TOY_000":"TOY_000.webp","TOY_006":"TOY_006.webp","TOY_037":"TOY_037.webp","TOY_100":"TOY_100.webp","TOY_357":"TOY_357.webp","TOY_371":"TOY_371.webp","TOY_372":"TOY_372.webp","TOY_374":"TOY_374.webp","TOY_377":"TOY_377.webp","TOY_378":"TOY_378.webp","TOY_386":"TOY_386.webp","TOY_506":"TOY_506.webp","TOY_508":"TOY_508.webp","TOY_518":"TOY_518.webp","TOY_528":"TOY_528.webp","TOY_601":"TOY_601.webp","TOY_601t":"TOY_601t.webp","TOY_601t2":"TOY_601t2.webp","TOY_800":"TOY_800.webp","TOY_803":"TOY_803.webp","TOY_805":"TOY_805.webp","TOY_806":"TOY_806.webp","TOY_812":"TOY_812.webp","TOY_851":"TOY_851.webp","TOY_866":"TOY_866.webp","TOY_877":"TOY_877.webp","TRL_092":"TRL_092.webp","TRL_223":"TRL_223.webp","TRL_254":"TRL_254.webp","TRL_254a":"TRL_254a.webp","TRL_254b":"TRL_254b.webp","TRL_254t":"TRL_254t.webp","TRL_310":"TRL_310.webp","TRL_313":"TRL_313.webp","TRL_317":"TRL_317.webp","TRL_327":"TRL_327.webp","TRL_328":"TRL_328.webp","TRL_345":"TRL_345.webp","TRL_348":"TRL_348.webp","TRL_348t":"TRL_348t.webp","TRL_363":"TRL_363.webp","TRL_363t":"TRL_363t.webp","TRL_390":"TRL_390.webp","TRL_400":"TRL_400.webp","TRL_502":"TRL_502.webp","TRL_505":"TRL_505.webp","TRL_506":"TRL_506.webp","TRL_516":"TRL_516.webp","TRL_522":"TRL_522.webp","TRL_526":"TRL_526.webp","TRL_541":"TRL_541.webp","TRL_541t":"TRL_541t.webp","TRL_542":"TRL_542.webp","TRL_900":"TRL_900.webp","TSC_026":"TSC_026.webp","TSC_026t":"TSC_026t.webp","TSC_029":"TSC_029.webp","TSC_029t":"TSC_029t.webp","TSC_029t2":"TSC_029t2.webp","TSC_030":"TSC_030.webp","TSC_030t2":"TSC_030t2.webp","TSC_032":"TSC_032.webp","TSC_032t":"TSC_032t.webp","TSC_032t2":"TSC_032t2.webp","TSC_055":"TSC_055.webp","TSC_056":"TSC_056.webp","TSC_059":"TSC_059.webp","TSC_065":"TSC_065.webp","TSC_071":"TSC_071.webp","TSC_073":"TSC_073.webp","TSC_076t":"TSC_076t.webp","TSC_076t2":"TSC_076t2.webp","TSC_076t3":"TSC_076t3.webp","TSC_083":"TSC_083.webp","TSC_209":"TSC_209.webp","TSC_216":"TSC_216.webp","TSC_216t":"TSC_216t.webp","TSC_219":"TSC_219.webp","TSC_219t":"TSC_219t.webp","TSC_219t2":"TSC_219t2.webp","TSC_219t3":"TSC_219t3.webp","TSC_219t4":"TSC_219t4.webp","TSC_632":"TSC_632.webp","TSC_638":"TSC_638.webp","TSC_639":"TSC_639.webp","TSC_639t":"TSC_639t.webp","TSC_639t2":"TSC_639t2.webp","TSC_639t3":"TSC_639t3.webp","TSC_642":"TSC_642.webp","TSC_644":"TSC_644.webp","TSC_644t":"TSC_644t.webp","TSC_647":"TSC_647.webp","TSC_650":"TSC_650.webp","TSC_650a":"TSC_650a.webp","TSC_650d":"TSC_650d.webp","TSC_650t":"TSC_650t.webp","TSC_650t4":"TSC_650t4.webp","TSC_651":"TSC_651.webp","TSC_653":"TSC_653.webp","TSC_656":"TSC_656.webp","TSC_656t":"TSC_656t.webp","TSC_657":"TSC_657.webp","TSC_660":"TSC_660.webp","TSC_660t":"TSC_660t.webp","TSC_827":"TSC_827.webp","TSC_828":"TSC_828.webp","TSC_908":"TSC_908.webp","TSC_923":"TSC_923.webp","TSC_926":"TSC_926.webp","TSC_929":"TSC_929.webp","TSC_937":"TSC_937.webp","TSC_937t":"TSC_937t.webp","TSC_937t2":"TSC_937t2.webp","TSC_937t3":"TSC_937t3.webp","TSC_943":"TSC_943.webp","TSC_948":"TSC_948.webp","TSC_950":"TSC_950.webp","TSC_950t":"TSC_950t.webp","TSC_950t2":"TSC_950t2.webp","TSC_962":"TSC_962.webp","TSC_962t":"TSC_962t.webp","TSC_963":"TSC_963.webp","TTN_042":"TTN_042.webp","TTN_042t":"TTN_042t.webp","TTN_075":"TTN_075.webp","TTN_075t":"TTN_075t.webp","TTN_075t2":"TTN_075t2.webp","TTN_075t3":"TTN_075t3.webp","TTN_085":"TTN_085.webp","TTN_087":"TTN_087.webp","TTN_092":"TTN_092.webp","TTN_092e2t":"TTN_092e2t.webp","TTN_092t":"TTN_092t.webp","TTN_092t1":"TTN_092t1.webp","TTN_092t2":"TTN_092t2.webp","TTN_092t3":"TTN_092t3.webp","TTN_317":"TTN_317.webp","TTN_401":"TTN_401.webp","TTN_415":"TTN_415.webp","TTN_415t":"TTN_415t.webp","TTN_415t2":"TTN_415t2.webp","TTN_415t3":"TTN_415t3.webp","TTN_429":"TTN_429.webp","TTN_429t":"TTN_429t.webp","TTN_429t2":"TTN_429t2.webp","TTN_429t3":"TTN_429t3.webp","TTN_476":"TTN_476.webp","TTN_477":"TTN_477.webp","TTN_477t1":"TTN_477t1.webp","TTN_480":"TTN_480.webp","TTN_480t":"TTN_480t.webp","TTN_480t1":"TTN_480t1.webp","TTN_480t2":"TTN_480t2.webp","TTN_480t3":"TTN_480t3.webp","TTN_480t4":"TTN_480t4.webp","TTN_480t5":"TTN_480t5.webp","TTN_480t6":"TTN_480t6.webp","TTN_480t7":"TTN_480t7.webp","TTN_485":"TTN_485.webp","TTN_504":"TTN_504.webp","TTN_719t":"TTN_719t.webp","TTN_719t1":"TTN_719t1.webp","TTN_719t2":"TTN_719t2.webp","TTN_719t3":"TTN_719t3.webp","TTN_719t4":"TTN_719t4.webp","TTN_719t5":"TTN_719t5.webp","TTN_719t6":"TTN_719t6.webp","TTN_719t7":"TTN_719t7.webp","TTN_721":"TTN_721.webp","TTN_721t":"TTN_721t.webp","TTN_721t1":"TTN_721t1.webp","TTN_721t2":"TTN_721t2.webp","TTN_722":"TTN_722.webp","TTN_724":"TTN_724.webp","TTN_724t":"TTN_724t.webp","TTN_737":"TTN_737.webp","TTN_737t":"TTN_737t.webp","TTN_737t1":"TTN_737t1.webp","TTN_737t2":"TTN_737t2.webp","TTN_737t3":"TTN_737t3.webp","TTN_800":"TTN_800.webp","TTN_800t":"TTN_800t.webp","TTN_800t2":"TTN_800t2.webp","TTN_800t3":"TTN_800t3.webp","TTN_812":"TTN_812.webp","TTN_812t":"TTN_812t.webp","TTN_830":"TTN_830.webp","TTN_831":"TTN_831.webp","TTN_833t":"TTN_833t.webp","TTN_843t1":"TTN_843t1.webp","TTN_851":"TTN_851.webp","TTN_852":"TTN_852.webp","TTN_858":"TTN_858.webp","TTN_858t1":"TTN_858t1.webp","TTN_858t2":"TTN_858t2.webp","TTN_858t3":"TTN_858t3.webp","TTN_860":"TTN_860.webp","TTN_862":"TTN_862.webp","TTN_862t1":"TTN_862t1.webp","TTN_862t2":"TTN_862t2.webp","TTN_862t3":"TTN_862t3.webp","TTN_862t4":"TTN_862t4.webp","TTN_903":"TTN_903.webp","TTN_903t":"TTN_903t.webp","TTN_903t2":"TTN_903t2.webp","TTN_903t3":"TTN_903t3.webp","TTN_903t4":"TTN_903t4.webp","TTN_906":"TTN_906.webp","TTN_907":"TTN_907.webp","TTN_924":"TTN_924.webp","TTN_930":"TTN_930.webp","TTN_930t":"TTN_930t.webp","TTN_940":"TTN_940.webp","TTN_940a":"TTN_940a.webp","TTN_940b":"TTN_940b.webp","TTN_951":"TTN_951.webp","TTN_951t":"TTN_951t.webp","TTN_954":"TTN_954.webp","TTN_955":"TTN_955.webp","TTN_955A":"TTN_955A.webp","TTN_955B":"TTN_955B.webp","TTN_960":"TTN_960.webp","TTN_960t":"TTN_960t.webp","TTN_960t2":"TTN_960t2.webp","TTN_960t3":"TTN_960t3.webp","TTN_960t4":"TTN_960t4.webp","TTN_960t5":"TTN_960t5.webp","TTN_960t6":"TTN_960t6.webp","ULD_135":"ULD_135.webp","ULD_135a":"ULD_135a.webp","ULD_135at":"ULD_135at.webp","ULD_135b":"ULD_135b.webp","ULD_139":"ULD_139.webp","ULD_145":"ULD_145.webp","ULD_152":"ULD_152.webp","ULD_155":"ULD_155.webp","ULD_155p":"ULD_155p.webp","ULD_156":"ULD_156.webp","ULD_156t3":"ULD_156t3.webp","ULD_171":"ULD_171.webp","ULD_173":"ULD_173.webp","ULD_177":"ULD_177.webp","ULD_178":"ULD_178.webp","ULD_181":"ULD_181.webp","ULD_185":"ULD_185.webp","ULD_186":"ULD_186.webp","ULD_189":"ULD_189.webp","ULD_191":"ULD_191.webp","ULD_193":"ULD_193.webp","ULD_205":"ULD_205.webp","ULD_208":"ULD_208.webp","ULD_216":"ULD_216.webp","ULD_217":"ULD_217.webp","ULD_238":"ULD_238.webp","ULD_239":"ULD_239.webp","ULD_258":"ULD_258.webp","ULD_271":"ULD_271.webp","ULD_273":"ULD_273.webp","ULD_274":"ULD_274.webp","ULD_275":"ULD_275.webp","ULD_280":"ULD_280.webp","ULD_282":"ULD_282.webp","ULD_291p":"ULD_291p.webp","ULD_304":"ULD_304.webp","ULD_433":"ULD_433.webp","ULD_433p":"ULD_433p.webp","ULD_616":"ULD_616.webp","ULD_705":"ULD_705.webp","ULD_705t":"ULD_705t.webp","ULD_721":"ULD_721.webp","ULD_723":"ULD_723.webp","ULD_726":"ULD_726.webp","UNG_015":"UNG_015.webp","UNG_018":"UNG_018.webp","UNG_019":"UNG_019.webp","UNG_024":"UNG_024.webp","UNG_028":"UNG_028.webp","UNG_028t":"UNG_028t.webp","UNG_029":"UNG_029.webp","UNG_032":"UNG_032.webp","UNG_057":"UNG_057.webp","UNG_057t1":"UNG_057t1.webp","UNG_060":"UNG_060.webp","UNG_064":"UNG_064.webp","UNG_067t1":"UNG_067t1.webp","UNG_079":"UNG_079.webp","UNG_084":"UNG_084.webp","UNG_085":"UNG_085.webp","UNG_087":"UNG_087.webp","UNG_100":"UNG_100.webp","UNG_103":"UNG_103.webp","UNG_108":"UNG_108.webp","UNG_111":"UNG_111.webp","UNG_111t1":"UNG_111t1.webp","UNG_116t":"UNG_116t.webp","UNG_205":"UNG_205.webp","UNG_801":"UNG_801.webp","UNG_803":"UNG_803.webp","UNG_806":"UNG_806.webp","UNG_808":"UNG_808.webp","UNG_809":"UNG_809.webp","UNG_809t1":"UNG_809t1.webp","UNG_810":"UNG_810.webp","UNG_814":"UNG_814.webp","UNG_817":"UNG_817.webp","UNG_823":"UNG_823.webp","UNG_829t1":"UNG_829t1.webp","UNG_829t2":"UNG_829t2.webp","UNG_829t3":"UNG_829t3.webp","UNG_836":"UNG_836.webp","UNG_852":"UNG_852.webp","UNG_856":"UNG_856.webp","UNG_907":"UNG_907.webp","UNG_912":"UNG_912.webp","UNG_914":"UNG_914.webp","UNG_914t1":"UNG_914t1.webp","UNG_919":"UNG_919.webp","UNG_920t1":"UNG_920t1.webp","UNG_920t2":"UNG_920t2.webp","UNG_927":"UNG_927.webp","UNG_933":"UNG_933.webp","UNG_934t1":"UNG_934t1.webp","UNG_934t2":"UNG_934t2.webp","UNG_940t8":"UNG_940t8.webp","UNG_941":"UNG_941.webp","UNG_942t":"UNG_942t.webp","UNG_948":"UNG_948.webp","UNG_954t1":"UNG_954t1.webp","UNG_955":"UNG_955.webp","UNG_956":"UNG_956.webp","UNG_957":"UNG_957.webp","UNG_957t1":"UNG_957t1.webp","UNG_963":"UNG_963.webp","UNG_999t10":"UNG_999t10.webp","UNG_999t13":"UNG_999t13.webp","UNG_999t14":"UNG_999t14.webp","UNG_999t2":"UNG_999t2.webp","UNG_999t2t1":"UNG_999t2t1.webp","UNG_999t3":"UNG_999t3.webp","UNG_999t4":"UNG_999t4.webp","UNG_999t5":"UNG_999t5.webp","UNG_999t6":"UNG_999t6.webp","UNG_999t7":"UNG_999t7.webp","UNG_999t8":"UNG_999t8.webp","VAC_329":"VAC_329.webp","VAC_340":"VAC_340.webp","VAC_412":"VAC_412.webp","VAC_412t":"VAC_412t.webp","VAC_413":"VAC_413.webp","VAC_413t":"VAC_413t.webp","VAC_426":"VAC_426.webp","VAC_428":"VAC_428.webp","VAC_431":"VAC_431.webp","VAC_439":"VAC_439.webp","VAC_446":"VAC_446.webp","VAC_508":"VAC_508.webp","VAC_509":"VAC_509.webp","VAC_512":"VAC_512.webp","VAC_520":"VAC_520.webp","VAC_520t":"VAC_520t.webp","VAC_520t2":"VAC_520t2.webp","VAC_907":"VAC_907.webp","VAC_907t1":"VAC_907t1.webp","VAC_907t2":"VAC_907t2.webp","VAC_907t3":"VAC_907t3.webp","VAC_926t":"VAC_926t.webp","VAC_933":"VAC_933.webp","VAC_933t":"VAC_933t.webp","VAC_940":"VAC_940.webp","VAC_940t":"VAC_940t.webp","VAC_948":"VAC_948.webp","VAC_953":"VAC_953.webp","VAC_958":"VAC_958.webp","WC_006":"WC_006.webp","WC_028":"WC_028.webp","WC_033":"WC_033.webp","WC_034t":"WC_034t.webp","WC_034t2":"WC_034t2.webp","WC_034t3":"WC_034t3.webp","WC_034t4":"WC_034t4.webp","WC_034t5":"WC_034t5.webp","WC_034t6":"WC_034t6.webp","WC_034t7":"WC_034t7.webp","WC_034t8":"WC_034t8.webp","WC_035":"WC_035.webp","WC_041":"WC_041.webp","WC_042":"WC_042.webp","WC_701":"WC_701.webp","WC_803":"WC_803.webp","WON_012":"WON_012.webp","WON_014":"WON_014.webp","WON_014s":"WON_014s.webp","WON_014s2":"WON_014s2.webp","WON_018":"WON_018.webp","WON_024":"WON_024.webp","WON_025":"WON_025.webp","WON_031":"WON_031.webp","WON_037":"WON_037.webp","WON_040":"WON_040.webp","WON_058":"WON_058.webp","WON_062":"WON_062.webp","WON_065":"WON_065.webp","WON_067":"WON_067.webp","WON_076":"WON_076.webp","WON_076t":"WON_076t.webp","WON_082":"WON_082.webp","WON_085":"WON_085.webp","WON_113":"WON_113.webp","WON_113a":"WON_113a.webp","WON_113b":"WON_113b.webp","WON_114":"WON_114.webp","WON_117":"WON_117.webp","WON_133":"WON_133.webp","WON_137":"WON_137.webp","WON_145":"WON_145.webp","WON_146":"WON_146.webp","WON_306":"WON_306.webp","WON_312":"WON_312.webp","WON_315":"WON_315.webp","WON_316":"WON_316.webp","WON_317":"WON_317.webp","WON_320":"WON_320.webp","WON_324":"WON_324.webp","WON_328":"WON_328.webp","WON_329":"WON_329.webp","WON_335":"WON_335.webp","WON_336":"WON_336.webp","WON_339":"WON_339.webp","WON_341":"WON_341.webp","WON_345":"WON_345.webp","WON_351":"WON_351.webp","WORK_002":"WORK_002.webp","WORK_012":"WORK_012.webp","WORK_024":"WORK_024.webp","WORK_024t":"WORK_024t.webp","WORK_026":"WORK_026.webp","WORK_043":"WORK_043.webp","WORK_050":"WORK_050.webp","WORK_050t":"WORK_050t.webp","WW_001":"WW_001.webp","WW_001t":"WW_001t.webp","WW_001t11":"WW_001t11.webp","WW_001t12":"WW_001t12.webp","WW_001t13":"WW_001t13.webp","WW_001t14":"WW_001t14.webp","WW_001t16":"WW_001t16.webp","WW_001t17":"WW_001t17.webp","WW_001t18":"WW_001t18.webp","WW_001t2":"WW_001t2.webp","WW_001t23":"WW_001t23.webp","WW_001t24":"WW_001t24.webp","WW_001t25":"WW_001t25.webp","WW_001t26":"WW_001t26.webp","WW_001t27":"WW_001t27.webp","WW_001t3":"WW_001t3.webp","WW_001t4":"WW_001t4.webp","WW_001t5":"WW_001t5.webp","WW_001t7":"WW_001t7.webp","WW_001t8":"WW_001t8.webp","WW_001t9":"WW_001t9.webp","WW_009":"WW_009.webp","WW_044":"WW_044.webp","WW_044t":"WW_044t.webp","WW_080":"WW_080.webp","WW_090":"WW_090.webp","WW_090t":"WW_090t.webp","WW_091":"WW_091.webp","WW_331":"WW_331.webp","WW_331t":"WW_331t.webp","WW_357":"WW_357.webp","WW_377":"WW_377.webp","WW_394":"WW_394.webp","WW_422":"WW_422.webp","WW_425":"WW_425.webp","WW_427":"WW_427.webp","WW_430":"WW_430.webp","WW_434":"WW_434.webp","WW_818":"WW_818.webp","WW_823":"WW_823.webp","YOD_010":"YOD_010.webp","YOD_013":"YOD_013.webp","YOD_020":"YOD_020.webp","YOD_022":"YOD_022.webp","YOD_026":"YOD_026.webp","YOD_041":"YOD_041.webp","YOD_041t":"YOD_041t.webp","YOG_082":"YOG_082.webp","YOG_300":"YOG_300.webp","YOG_507":"YOG_507.webp","YOG_510":"YOG_510.webp","YOG_514":"YOG_514.webp","YOG_516":"YOG_516.webp","YOG_516t":"YOG_516t.webp","YOG_516t2":"YOG_516t2.webp","YOG_516t3":"YOG_516t3.webp","YOG_522":"YOG_522.webp","YOG_524":"YOG_524.webp","YOG_525":"YOG_525.webp","YOG_525t":"YOG_525t.webp","YOP_015":"YOP_015.webp","YOP_015t":"YOP_015t.webp","YOP_017":"YOP_017.webp","YOP_019":"YOP_019.webp","YOP_019t":"YOP_019t.webp","YOP_020":"YOP_020.webp","YOP_023":"YOP_023.webp","YOP_026":"YOP_026.webp","YOP_032":"YOP_032.webp","YOP_035":"YOP_035.webp","ds1_whelptoken":"ds1_whelptoken.webp","hexfrog":"hexfrog.webp","nythendra.reformed.1":"EDR_818.webp","nythendra.reformed.2":"EDR_818.webp","nythendra.reformed.3":"EDR_818.webp","nythendra.reformed.4":"EDR_818.webp","nythendra.reformed.5":"EDR_818.webp","nythendra.reformed.6":"EDR_818.webp","tt_010":"tt_010.webp","tt_010a":"tt_010a.webp"};
// Printed text from the same pinned representative records; not dynamic effect calculations.
const printedText={"CS2_182": "", "CS2_179": "嘲讽", "CS2_029": "造成6点伤害。", "EX1_096": "亡语：抽一张牌。", "FP1_007": "亡语：召唤一个4/4的蛛魔。", "CS2_122": "你的其他随从拥有+1攻击力。", "ULD_205": "复生", "ULD_208": "嘲讽，复生。亡语：为你的英雄恢复3点生命值。", "CS2_188": "战吼：在本回合中，使一个随从获得+2攻击力。", "EX1_019": "战吼：使一个友方随从获得+1/+1。", "CS2_024": "对一个角色造成3点伤害，并使其冻结。", "EX1_010": "潜行", "CS2_222": "你的其他随从拥有+1/+1。", "CS2_106": "", "FP1_021": "亡语：对所有随从造成1点伤害。", "HERO_08bp": "英雄技能\n造成1点伤害。", "HERO_01bp": "英雄技能\n获得2点护甲值。", "GAME_005": "在本回合中，获得一个\n法力水晶。", "EX1_608": "你的法术的法力值消耗减少（1）点（但不能少于1点）。", "BT_733": "所有随从受到的法术伤害翻倍。", "CS2_117": "战吼：\n恢复3点生命值。", "HERO_08": "", "HERO_01": "", "UNG_029": "从你的牌库中发现一张法术牌的复制。"};
const types={play_card:'出牌',attack:'攻击',use_hero_power:'英雄技能',end_turn:'结束回合',concede:'认输',select_choice:'提交选择',use_hand_action:'手牌主动操作',use_location:'使用地标',use_minion_ability:'随从能力',launch_starship:'发射星舰',use_interactable:'交互物'};
const errors={invalid_action:'操作不合法，请按当前合法操作重新选择。',stale_observation:'局面已变化，旧操作已拒绝；请根据刷新后的局面重选。',unsupported_rule:'此来源的规则尚未支持玩家接口。',unsupported_target_domain:'此目标范围尚未支持玩家接口。',enumeration_limit:'选择组合超出枚举预算，请使用上方选择面板。',rule_error:'引擎无法枚举此局面的完整操作。',resolution_failed:'引擎结算失败，本次操作已回滚。',seat_session_required:'原对局会话已失效，请点击创建新局。',host_error:'本地服务处理失败，请查看服务与演示配置。',origin_rejected:'请使用 127.0.0.1 的本地页面。'};
let resetArmed=false, concedeArmed=false, selected=null;
let previewTimer=null;
let tabletopDrag=null, dragClickUntil=0, dragClickRef=null;
let releasedCardPose=null, presentationEpoch=0;
let cardCatalog=null;
let cardCatalogRequest=null,assemblyMetadataMessage=null;
let assemblySelection=null;
let choiceSelection=null,choiceMetadataMessage=null;
const cardCatalogById=new Map();
let labReadOnly=false,labRequest=null;
const cardKindNames={minion:'随从',spell:'法术',weapon:'武器',location:'地标',hero:'英雄',hero_power:'英雄技能',enchantment:'附魔'};
const handReasons={game_not_playing:'对局已结束，请创建新局。',opening_pending:'完成双方换牌后可加牌。',choice_pending:'请先完成当前选择。',not_your_turn:'自己的回合才能加牌。',handoff_pending:'请先完成座位交接。',hand_full:'手牌已满，请先打出一些牌。',choice_only:'此项是选择专用定义，不能直接加入手牌。',card_not_hand_playable:'此类型不能直接加入手牌。',unknown_card:'当前模拟器尚未接入这张牌。'};
handReasons.special_card_template='此项需要专用场景生成，不能直接加入手牌。';
Object.assign(errors,{unknown_card:handReasons.unknown_card,card_not_hand_playable:handReasons.card_not_hand_playable,choice_only:handReasons.choice_only,hand_full:handReasons.hand_full,special_card_template:handReasons.special_card_template});
errors.test_hand_adjustment_unavailable='当前局面无法加入卡牌，原局面已保留。';
let botTimer=null, botGeneration=0, botPaused=false, pauseAfterWork=false, botClientError='';
const runningAnimations=new Set();
let token=sessionStorage.getItem('hs-seat')||'', message=null, busy=false;
const manaReasons={game_not_playing:'对局已结束，请创建新局。',opening_pending:'完成换牌后可调整法力。',choice_pending:'完成当前选择后可调整法力。',not_your_turn:'交接到当前回合的玩家后可调整法力。',special_mana_active:'当前有过载或临时法力，结清后可调整。'};
Object.assign(errors,{invalid_mana:'请输入 0–10 之间的整数。',mana_above_cap:'不能超过当前对局的法力上限。',test_adjustment_unavailable:'当前局面无法调整法力，原局面已保留。',...manaReasons,handoff_pending:'请先完成座位交接。'});
Object.assign(errors,{stale_opponent_step:'托管状态已更新，请按最新局面重试。',invalid_opponent:'请选择电脑托管或双人手动。',opponent_controls_seat:'请先暂停托管，再交接座位。',opponent_disabled:'对手托管已关闭。',opponent_paused:'对手托管已暂停。',opponent_not_acting:'当前不需要对手操作。',enumeration_failed:'当前规则无法完整列出操作，可切换手动查看。',choice_unavailable:'当前选择无法自动完成，可切换手动查看。',action_budget_exhausted:'本轮自动操作达到上限，可重试或手动接管。',command_rejected:'操作未被接受，可刷新后重试。',opponent_failed:'操作结算失败，可重试或手动接管。',no_legal_actions:'当前没有可继续的合法操作。'});
function notice(s){$('error').textContent=s||'';}
// Bounded per-seat diagnostics. Only public scene counts and the acting player's chosen card.
const perfLog=(()=>{
    const key='hs-ui-timings-v1',limit=150;let rows=[];
    try{const raw=sessionStorage.getItem(key);if(raw&&raw.length<512000){const saved=JSON.parse(raw);if(Array.isArray(saved))rows=saved.filter(r=>r&&typeof r==='object'&&r.stages_ms&&typeof r.path==='string').slice(-limit);}}catch{}
    for(const row of rows)if(row.status==='running')row.status='interrupted';
    const copy=value=>JSON.parse(JSON.stringify(value));
    function paint(){
        if(!$('performance-summary'))return;
        const latest=[...rows].reverse().find(r=>['action','opponent/step'].includes(r.path))||rows.at(-1);
        $('performance-summary').textContent=latest?`${latest.card_name||latest.action_type||latest.path} · ${latest.status==='running'?'处理中：'+latest.phase:latest.status==='interrupted'?'上次操作被刷新或中断':(latest.stages_ms.interaction_ms??latest.stages_ms.http_ms??0).toFixed(0)+' ms'}${latest.server_enabled?' · 前后端已关联':' · 仅前端/请求计时'}`:'尚无耗时记录。操作后会自动记录，可导出用于排查。';
        $('performance-records').textContent=JSON.stringify(rows.slice(-8),null,2);
    }
    function save(){try{sessionStorage.setItem(key,JSON.stringify(rows));}catch{}paint();}
    function scene(){
        if(!message?.observation)return{};
        const own=message.observation.players.find(p=>p.id===message.seat),other=message.observation.players.find(p=>p.id!==message.seat);
        return{seat:message.seat,turn:message.observation.turn,friendly_board:own.board.length,enemy_board:other.board.length,friendly_hand:own.hand.length,enemy_hand:other.hand.length};
    }
    function start(path,action){
        const c=message?.observation&&action?entities()[source(action)]:null;
        const row={ui_id:crypto.randomUUID().replaceAll('-',''),at:new Date().toISOString(),path,
            action_type:action?.type,card_id:c?.card_id?.slice(0,120),card_name:c?name(c).slice(0,120):undefined,
            scene:scene(),visibility:document.visibilityState,status:'running',phase:'request',stages_ms:{},server_ms:{},started:performance.now()};
        rows.push(row);if(rows.length>limit)rows.shift();save();return row;
    }
    function failure(row,e){row.status='error';row.error_code=typeof e?.code==='string'?e.code:e?.name||'Error';save();}
    function stage(row,name,fn){
        row.phase=name;save();const started=performance.now();
        const done=()=>{row.stages_ms[name]=Math.round(((row.stages_ms[name]||0)+performance.now()-started)*1000)/1000;save();};
        try{const result=fn();if(result?.then)return result.then(value=>{done();return value;},e=>{done();failure(row,e);throw e;});done();return result;}
        catch(e){done();failure(row,e);throw e;}
    }
    function response(row,r){
        row.http_status=r.status;row.server_enabled=r.headers.get('X-UI-Diagnostics')==='1';
        row.request_id=r.headers.get('X-Request-ID')||undefined;
        for(const metric of (r.headers.get('Server-Timing')||'').split(',')){
            const match=metric.trim().match(/^([a-z_]+);dur=([0-9.]+)$/);
            if(match&&Number.isFinite(Number(match[2])))row.server_ms[match[1]]=Number(match[2]);
        }
    }
    function finish(row){
        row.stages_ms.interaction_ms=Math.round((performance.now()-row.started)*1000)/1000;delete row.started;
        row.end_visibility=document.visibilityState;if(row.status==='running')row.status='complete';row.phase='finished';save();
        if(row.server_enabled&&row.request_id&&token&&!['create','handoff'].includes(row.path)){
            const payload={};for(const k of ['ui_id','request_id','path','action_type','card_id','card_name','status','error_code','stages_ms','server_ms','scene'])if(row[k]!==undefined)payload[k]=row[k];
            // Raw fetch prevents telemetry from recursively logging itself. Failure never blocks play.
            void fetch('/api/diagnostics/client',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify(payload),keepalive:true}).then(async r=>{row.persisted=r.ok&&(await r.json()).recorded===true;save();}).catch(()=>{row.persisted=false;save();});
        }
    }
    function reset(){rows=[];try{sessionStorage.removeItem(key);}catch{}save();}
    function download(){
        const blob=new Blob([JSON.stringify({version:1,exported_at:new Date().toISOString(),records:rows},null,2)],{type:'application/json'});
        const url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download='hearthstone-timings-'+new Date().toISOString().replaceAll(':','-')+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    }
    $('export-performance')?.addEventListener('click',download);
    window.hsUiDiagnostics={records:()=>copy(rows),download};paint();
    return{start,stage,response,finish,failure,reset,paint};
})();
function node(tag,text,cls){const n=document.createElement(tag);if(text!=null)n.textContent=text;if(cls)n.className=cls;return n;}
function button(text,fn){const n=node('button',text);n.disabled=busy;n.onclick=fn;return n;}
function clearView(){choiceSelection=null;choiceMetadataMessage=null;releasedCardPose=null;cancelTabletopDrag(false);closeBranchChoice();closeCardLab(true);cardCatalog=null;stopBotTimer();botPaused=false;pauseAfterWork=false;botClientError='';hidePreview();clearTargetLine();clearEffects();$('interaction-hint').textContent='';$('interaction-options').replaceChildren();$('cancel-selection').hidden=true;selected=null;message=null;$('diagnostics').open=false;$('mana-feedback').textContent='';resetArmed=false;concedeArmed=false;for(const id of ['players','logs','actions','choice','source','type'])$(id).replaceChildren();$('dto').textContent='';$('game').hidden=true;$('curtain').hidden=true;$('welcome').hidden=false;}
async function api(path,body={},trace=null){
    const own=!trace,row=trace||perfLog.start(path),started=performance.now();
    try{
        const r=await perfLog.stage(row,'fetch_ms',()=>fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token,'X-UI-Trace-ID':row.ui_id},body:JSON.stringify(body)}));
        perfLog.response(row,r);const data=await perfLog.stage(row,'decode_ms',()=>r.json());row.stages_ms.http_ms=performance.now()-started;
        if(data.error){row.status='error';row.error_code=data.error;}
        if(!r.ok){if(data.error==='seat_session_required'){token='';sessionStorage.removeItem('hs-seat');clearView();throw new Error('原对局会话已失效。点击「创建 / 重置对局」即可开始新局，无需重启服务。');}const error=new Error(errors[data.error]||data.error);error.code=data.error;throw error;}
        return data;
    }catch(e){row.stages_ms.http_ms=performance.now()-started;perfLog.failure(row,e);throw e;}
    finally{if(own)perfLog.finish(row);}
}
function saveToken(t){
    if(token!==t){
        perfLog.reset();
        cardCatalog=null;cardCatalogById.clear();cardCatalogRequest=null;
    }
    token=t;sessionStorage.setItem('hs-seat',t);
}
async function work(fn){if(busy||labReadOnly)return;cancelTabletopDrag(false);clearEffects();stopBotTimer();busy=true;document.body.dataset.busy='true';document.body.dataset.presentationPhase='request';document.querySelectorAll('button').forEach(b=>b.disabled=true);$('test-mana').disabled=true;if(message&&!message.handoff)updateEnd();updateCardLabControls();updateBotControls();try{notice('');await fn();}catch(e){notice(e.message);}finally{busy=false;document.body.dataset.busy='false';document.body.dataset.presentationPhase='idle';document.querySelectorAll('button').forEach(b=>b.disabled=false);if(message&&!message.handoff){updateEnd();updateTestControls();}updateAssemblyControls();updateChoiceControls();updateBotControls();if(pauseAfterWork&&message&&!message.handoff){pauseAfterWork=false;void setOpponent('human');}else scheduleBot();}}
function name(c){return c?message.names?.[c.card_id]||c.card_id||'未知牌背':'无';}
async function loadCardCatalog(){
    if(cardCatalog)return cardCatalog;
    if(!cardCatalogRequest){
        const request=api('catalog').then(data=>{
            if(cardCatalogRequest===request){
                cardCatalog=data;
                for(const card of data.cards)cardCatalogById.set(card.id,card);
            }
            return data;
        }).finally(()=>{if(cardCatalogRequest===request)cardCatalogRequest=null;});
        cardCatalogRequest=request;
    }
    return cardCatalogRequest;
}
function assemblyRecipe(id){
    if(typeof id!=='string'||!id.startsWith('assemble:')||id.length>8192)return null;
    try{
        const encoded=id.slice(9).replace(/-/g,'+').replace(/_/g,'/');
        const row=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Uint8Array.from(atob(encoded.padEnd(Math.ceil(encoded.length/4)*4,'=')),c=>c.charCodeAt(0))));
        if(!row||Object.keys(row).sort().join(',')!=='half,primary_card_id,secondary_card_id,version'||row.version!=='assemble-face-v1'||!['top','bottom'].includes(row.half))return null;
        return [row.primary_card_id,row.secondary_card_id].every(value=>typeof value==='string'&&value.length>0&&!value.startsWith('assemble:'))?row:null;
    }catch{return null;}
}
function artworkFile(id){return artwork[id]||artwork[assemblyRecipe(id)?.primary_card_id]||null;}
function assemblyFragments(id){
    const card=cardCatalogById.get(id);if(!card)return null;
    // The client's explicit '&' delimiter is presentation data, never a rule predicate.
    const text=card.text.replace(/~[A-Z][A-Z0-9_]*/g,'').trim(),split=text.indexOf('&');
    if(split>=0&&text.indexOf('&',split+1)<0)return {top:text.slice(0,split).trim(),bottom:text.slice(split+1).trim()};
    // This older face omits the delimiter; its reviewed source has one Deathrattle.
    if(id==='WON_317'&&text.startsWith('亡语：'))return {top:'亡语：',bottom:text.slice(3).trim()};
    return null;
}
function assemblyPresentation(id){
    const recipe=assemblyRecipe(id);if(!recipe)return null;
    const primary=cardCatalogById.get(recipe.primary_card_id),donor=cardCatalogById.get(recipe.secondary_card_id);
    const top=assemblyFragments(recipe.half==='top'?recipe.secondary_card_id:recipe.primary_card_id);
    const bottom=assemblyFragments(recipe.half==='bottom'?recipe.secondary_card_id:recipe.primary_card_id);
    return {recipe,primary,donor,top:top?.top,bottom:bottom?.bottom,
        text:top&&bottom?[top.top,bottom.bottom].filter(Boolean).join('\n'):null};
}
function loadAssemblyPresentation(){
    if(cardCatalog||assemblyMetadataMessage===message)return;
    const expected=message;assemblyMetadataMessage=expected;
    void loadCardCatalog().then(()=>{
        if(message!==expected||message.handoff)return;
        // Refresh disclosed cards without clearing a target/position selection.
        const visible=entities();
        for(const element of document.querySelectorAll('#players .card[data-ref]')){
            const card=visible[element.dataset.ref];if(!assemblyRecipe(card?.card_id))continue;
            const body=element.querySelector('.card-body');let text=body.querySelector('.card-text');
            if(!text){text=node('span',null,'card-text');body.append(text);}text.textContent=cardText(card);
        }
        if(message.observation.pending_choice?.purpose==='assemble')renderChoice();
    }).catch(()=>{
        if(message===expected&&message.observation.pending_choice?.purpose==='assemble'){
            assemblyMetadataMessage=null;renderAssembleChoice(message.observation.pending_choice,true);
        }
    });
}
function entityMap(observation){const map={};for(const p of observation.players)for(const c of [p.hero,p.hero_power,p.weapon,...p.additional_hero_powers,...p.board,...p.hand,...p.quests,...p.secrets,...p.pending_plays])if(c)map[c.ref]=c;return map;}
function entities(){return entityMap(message.observation);}
function source(a){return a.card||a.attacker||a.power||a.location||a.minion||a.starship||a.object||'';}
function ref(r){if(!r)return '无';const c=entities()[r];return c?`${name(c)} (${r})`:r;}
function actionLabel(a){let s=types[a.type]||a.type;if(source(a))s+=' · '+ref(source(a));if(a.target)s+=' → '+ref(a.target);if(a.defender)s+=' → '+ref(a.defender);if(a.position!=null)s+=` · 第${a.position+1}个位置`;if(a.side)s+=' · '+(a.side==='enemy'?'对方战场':'己方战场');if(a.branch)s+=' · 分支 '+a.branch;if(a.action_id||a.ability_id)s+=' · '+(a.action_id||a.ability_id);if(a.magnetic_target)s+=' · 磁力 '+ref(a.magnetic_target);if(a.body_targets||a.body_route)s+=' · '+JSON.stringify(a.body_targets||a.body_route);return s;}
async function submit(a){
    let trace;
    await work(async()=>{
        if(a.type==='concede'&&!concedeArmed){concedeArmed=true;notice('再次点击认输将结束当前座位的对局。');return;}
        concedeArmed=false;hidePreview();clearTargetLine();
        trace=perfLog.start('action',a);
        const before=perfLog.stage(trace,'capture_ms',()=>capturePresentation());
        before.release=releasedCardPose?.ref===source(a)&&releasedCardPose.revision===message.revision?releasedCardPose:null;releasedCardPose=null;
        const waiting=waitingCard(before,a);
        try{
            const data=await api('action',{revision:message.revision,action:a},trace);waiting?.();
            if(data.accepted)await presentReply(before,data,a,trace);
            else{perfLog.stage(trace,'render_ms',()=>render(data));trace.status='rejected';trace.error_code=data.command_error;notice(errors[data.command_error]||data.command_error);}
        }finally{waiting?.();}
    });
    if(trace)perfLog.finish(trace);
}
const keywordNames={taunt:'嘲讽',divine_shield:'圣盾',charge:'冲锋',rush:'突袭',windfury:'风怒',mega_windfury:'超级风怒',stealth:'潜行',poisonous:'剧毒',lifesteal:'吸血',reborn:'复生',immune:'免疫',deathrattle:'亡语',battlecry:'战吼',spell_damage:'法术伤害',frozen:'冻结'};
Object.assign(keywordNames,{quest:'任务',questline:'任务线',sidequest:'支线任务',secret:'奥秘',combo:'连击',outcast:'流放',finale:'压轴',manathirst:'法力渴求',quickdraw:'快枪手',magnetic:'磁力',colossal:'巨型',herald:'兆示',invoke:'祈求',shatter:'碎裂',shattered:'碎片',echo:'回响',rewind:'回溯',casts_when_drawn:'抽到时施放',twinspell:'双生法术',miniaturize:'微缩',gigantify:'巨化',mini:'微型',gigantic:'巨化形态',spellburst:'法术迸发',frenzy:'暴怒',corrupt:'腐蚀',corrupted:'已腐蚀',infuse:'注能',infused:'已注能',immune_while_attacking:'攻击时免疫',cant_be_frozen:'无法被冻结',deathrattle_suppressor:'亡语无效',hero_power_suppressor:'英雄技能无效',elusive:'无法被法术或技能指定',starship_piece:'星舰组件',titan:'泰坦',old_god:'古神'});
const imbuedPowerIds=new Set(['EDR_847p','EDR_850p','EDR_851p','EDR_445p','EDR_449p','EDR_448p','END_000p','END_003p']);
function powerImbue(c){
    if(c?.kind!=='hero_power'||!imbuedPowerIds.has(c.card_id))return null;
    const owner=message?.observation?.players.find(p=>p.id===c.controller);
    if(!owner||![owner.hero_power,...(owner.additional_hero_powers||[])].some(p=>p?.ref===c.ref))return null;
    const progress=owner.imbue;
    return Number.isInteger(progress?.level)&&progress.level>=0?progress:null;
}
function cardText(c,imbue=powerImbue(c)){
    const assembled=assemblyPresentation(c?.card_id);
    if(assembled)return assembled.text||(cardCatalog?'上半段与下半段来自所选素材。':'正在读取拼装效果…');
    const text=message.card_texts?.[c.card_id]??printedText[c.card_id];
    // These eight R-100 adapters all use the owner's public max(1, level) amount.
    // This formats the known card's text only; actions and resolution stay in the engine.
    const formatted=imbuedPowerIds.has(c.card_id)&&imbue&&text?text.replace(/\$?@/g,String(Math.max(1,imbue.level))):text;
    // '&' is the pinned client's dynamic-text marker, not a visible glyph.
    return formatted?.replace(/&(?![a-zA-Z#0-9]+;)/g,'');
}
function tauntFrame(){
    const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');
    svg.setAttribute('class','taunt-frame');svg.setAttribute('viewBox','0 0 100 120');svg.setAttribute('preserveAspectRatio','none');svg.setAttribute('aria-hidden','true');
    const shape='M 50 5 L 87 12 L 94 31 L 91 84 Q 83 103 50 115 Q 17 103 9 84 L 6 31 L 13 12 Z';
    for(const [color,width] of [['#27313a',11],['#d3e0e3',8],['#687d89',4],['#f6f8e9',1]]){
        const path=document.createElementNS(ns,'path');path.setAttribute('d',shape);path.setAttribute('fill','none');path.setAttribute('stroke',color);path.setAttribute('stroke-width',width);path.setAttribute('stroke-linejoin','round');svg.append(path);
    }
    return svg;
}
function minionStates(c,n){
    if(c.zone!=='board'||c.kind!=='minion')return;
    const keywords=c.keywords||[],shield=c.divine_shield===true||c.divine_shield?.active===true,ready=(message.actions||[]).some(a=>a.type==='attack'&&a.attacker===c.ref);
    n.classList.toggle('has-divine-shield',shield);n.classList.toggle('stealthed',keywords.includes('stealth'));
    n.classList.toggle('dormant',!!c.dormancy);n.classList.toggle('attack-ready',ready);
    const fresh=!!c.summoned_this_turn&&!c.attacks_this_turn&&!c.dormancy&&!ready&&!keywords.some(k=>k==='charge'||k==='rush');
    n.classList.toggle('sleeping',fresh);
    if(shield)n.append(node('span',null,'divine-bubble'));
    if(keywords.includes('stealth'))n.append(node('span',null,'stealth-veil'));
    if(c.dormancy){const seal=node('span',null,'dormant-seal');seal.append(node('b','☾'),node('small','休眠'+(c.dormancy.remaining_turns==null?'':` ${c.dormancy.remaining_turns}`)));n.append(seal);}
    if(fresh){const sleep=node('span','Z','sleep-runes');sleep.setAttribute('aria-hidden','true');n.append(sleep);}
    if(ready)n.append(node('span',null,'attack-ready-ring'));
    const marks=[['deathrattle','☠'],['reborn','↻'],['poisonous','☠'],['lifesteal','♥'],['windfury','≋'],['mega_windfury','≋'],['elusive','✧'],['immune','◇']];
    const rail=node('span',null,'state-rail');
    for(const [key,glyph] of marks)if(keywords.includes(key)||key==='deathrattle'&&c.has_deathrattle){
        const mark=node('span',glyph,'state-medallion state-'+key);mark.title=keywordNames[key];mark.setAttribute('aria-label',keywordNames[key]);rail.append(mark);
    }
    if(c.silenced){const mark=node('span','×','state-medallion state-silenced');mark.title='沉默';rail.append(mark);}
    if(rail.childNodes.length)n.append(rail);
    n.title=[name(c),...keywords.map(k=>keywordNames[k]||k),c.frozen?'冻结':'',fresh?'本回合刚召唤':'',c.dormancy?'休眠':''].filter(Boolean).join(' · ');
    if(c.health<c.max_health)n.querySelector('.health-orb')?.classList.add('damaged');
}
function card(c){
    const n=node('button',null,'card');n.type='button';n.disabled=busy;n.dataset.ref=c.ref;n.dataset.kind=c.kind||'unknown';n.dataset.zone=c.zone||'';
    const imbue=powerImbue(c);
    n.setAttribute('aria-label',name(c)+(imbue?`，灌注 ${imbue.level} 阶`:'')+(c.preparation?c.preparation.playable?'，预备就绪':'，已预备，本回合不能出牌':''));
    const art=node('span',null,'card-art');
    if(artworkFile(c.card_id)){const img=node('img');img.src='/assets/'+artworkFile(c.card_id);img.alt='';img.className='portrait';img.draggable=false;art.append(img);}
    else art.append(node('span',c.kind==='secret'?'?':'✦','art-fallback'));
    const body=node('span',null,'card-body');body.append(node('strong',name(c),'card-name'));
    const text=cardText(c,imbue);
    if(text)body.append(node('span',text,'card-text'));
    const onBoard=c.zone==='board',keywords=c.keywords||[],hasTaunt=c.kind==='minion'&&keywords.includes('taunt');
    const flags=[...keywords.filter(k=>!(hasTaunt&&k==='taunt')).map(k=>keywordNames[k]||k),c.frozen?'冻结':'',c.silenced?'沉默':'',c.dormancy?(c.dormancy.remaining_turns==null?'休眠':'休眠 '+c.dormancy.remaining_turns):''].filter(Boolean);
    if(flags.length)body.append(node('small',[...new Set(flags)].join(' · '),'card-flags'));
    n.append(art,body,node('span',({minion:'随从',spell:'法术',weapon:'武器',hero_power:'英雄技能',location:'地标',hero:'英雄'})[c.kind]||'','card-type'));
    if(c.cost)n.append(node('span',String(c.cost.amount),'cost-orb'));
    if(c.zone==='hand'&&c.preparation){
        const locked=!c.preparation.playable;
        n.classList.toggle('preparation-locked',locked);
        const status=node('span',locked?'已预备 · 本回合不能出牌':'预备就绪','preparation-status');
        status.title=locked?'预备已经结算；这张牌留在手中，本回合不能打出。':'已保留预备减费；是否可出牌以绿色高亮为准。';
        n.append(status);
    }
    if(['hero','minion','weapon'].includes(c.kind)&&c.attack!=null){
        if(c.attack>0||c.kind!=='hero')n.append(node('span',String(c.attack),'attack-orb'));
        n.append(node('span',String(c.kind==='weapon'?c.durability:c.health),'health-orb'+(c.kind==='weapon'?' durability-orb':'')));
    }else if((c.kind==='location'&&c.durability!=null)||c.durability)n.append(node('span',String(c.durability),'health-orb durability-orb'));
    if(c.armor)n.append(node('span',String(c.armor),'armor-orb'));
    n.classList.toggle('frozen',!!c.frozen);n.classList.toggle('taunt',hasTaunt);
    if(hasTaunt){
        // This badge describes the visible keyword; legal target highlights still come from actions.
        const inactive=!!c.dormancy||!!c.starship?.building||keywords.includes('stealth')||keywords.includes('immune');
        n.classList.toggle('taunt-guard',onBoard&&!inactive);n.classList.toggle('taunt-inactive',inactive);
        n.append(tauntFrame(),node('span','嘲讽','taunt-badge'));
    }
    if(c.kind==='location'&&onBoard&&c.location){
        const cooldown=c.location.cooldown_remaining,usable=(message.actions||[]).some(a=>a.type==='use_location'&&a.location===c.ref);
        n.dataset.cooldown=String(cooldown);n.classList.toggle('location-cooling',cooldown>0);n.classList.toggle('location-open',!!c.location.open);
        const status=node('span',cooldown>0?`冷却 ${cooldown}`:usable?'可使用':c.location.open?'已开启':'已关闭','location-status');
        status.title=cooldown>0?`还需经过本方 ${cooldown} 次回合开始`:'点击亮起的地标，再按提示选择目标';
        n.append(status);n.querySelector('.durability-orb')?.setAttribute('title','剩余耐久');
    }
    minionStates(c,n);
    n.classList.toggle('power-used',c.kind==='hero_power'&&c.uses_this_turn>=c.use_limit);
    if(imbue){
        n.dataset.imbueLevel=String(imbue.level);
        const badge=node('span',`灌注 ${imbue.level} 阶`,'imbue-badge');
        badge.title=`当前灌注 ${imbue.level} 阶`+(Number.isInteger(imbue.count)?`；累计灌注 ${imbue.count} 次`:'');
        n.append(badge);
    }
    n.onclick=()=>clickEntity(c.ref);
    n.onfocus=()=>schedulePreview(c,n);n.onblur=hidePreview;
    const wrap=node('div',null,'entity-wrap');wrap.append(n);
    // Keep hover stable when a fanned card lifts away from the pointer.
    wrap.onpointerenter=()=>schedulePreview(c,n);wrap.onpointerleave=hidePreview;
    return wrap;
}
function zone(label,cards,owner=null){
    const wrap=node('div',null,'card-zone');wrap.append(node('div',label,'hint'));
    const row=node('div',null,'zone');const visible=cards.filter(Boolean);row.style.setProperty('--hand-count',visible.length);
    visible.forEach((c,i)=>{
        if(owner!==null)row.append(positionButton(owner,i));
        const entity=card(c);entity.dataset.index=i;entity.dataset.count=visible.length;
        const offset=i-(visible.length-1)/2;
        entity.style.setProperty('--card-index',i);entity.style.setProperty('--hand-count',visible.length);
        entity.style.setProperty('--card-angle',`${offset*Math.min(3,14/Math.max(1,visible.length))}deg`);
        entity.style.setProperty('--card-lift',`${Math.abs(offset)*2}px`);
        row.append(entity);
    });
    if(owner!==null)row.append(positionButton(owner,visible.length));
    wrap.append(row);return wrap;
}
function player(p){
    const own=p.id===message.seat;
    const section=node('section',null,'player '+(own?'friendly':'enemy')+(p.id===message.observation.active_player?' active':''));
    section.dataset.playerId=p.id;
    const info=node('div',null,'player-info');info.append(node('span',`${own?'我方':'对手'} · 牌库 ${p.deck_count} / 手牌 ${p.hand.length}`));
    const mana=node('div',null,'mana-display');mana.append(node('strong',`${p.mana}/${p.max_mana}`));
    for(let i=0;i<Math.min(p.max_mana,10);i++)mana.append(node('span','◆',i<p.mana?'mana-crystal':'mana-crystal spent'));
    if(p.overload_locked||p.overload_owed)mana.append(node('small',`过载 ${p.overload_locked} / ${p.overload_owed}`));
    for(const [resource,amount] of Object.entries(p.resources||{}))if(amount){const chip=node('span',`${({corpses:'残骸'})[resource]||resource} ${amount}`,'resource-chip');chip.title='当前可用'+(({corpses:'残骸'})[resource]||resource);mana.append(chip);}
    info.append(mana);section.append(info);
    const deck=node('div',null,'deck-pile');deck.dataset.owner=p.id;deck.setAttribute('aria-label',`牌库剩余 ${p.deck_count} 张`);deck.append(node('span',String(p.deck_count),'deck-count'));section.append(deck);
    const heroRow=node('div',null,'hero-row');const weapon=node('div',null,'weapon-slot');if(p.weapon)weapon.append(card(p.weapon));
    const hero=node('div',null,'hero-slot');hero.append(card(p.hero));
    const powers=node('div',null,'powers-slot');for(const c of [p.hero_power,...p.additional_hero_powers].filter(Boolean))powers.append(card(c));heroRow.append(weapon,hero,powers);
    const board=zone('',p.board,p.id);board.classList.add('battle-row');
    if(own){section.append(board,heroRow);const hand=zone('你的手牌 · 拖动或点击出牌',p.hand);hand.classList.add('hand');section.append(hand);}
    else{const backs=node('div',null,'opponent-hand');for(const c of p.hand){const b=node('div',null,'card-back');b.dataset.ref=c.ref;b.title=c.card_id?name(c):'对方手牌';if(c.card_id)b.append(node('small',name(c)));backs.append(b);}section.append(backs,heroRow,board);}
    if(p.secrets.length||p.quests.length)section.append(zone('奥秘 / 任务',[...p.secrets,...p.quests]));
    if(p.pending_plays.length)section.append(zone('结算中的出牌',p.pending_plays));
    return section;
}
function renderActions(){const actions=(message.actions||[]).filter(a=>a.type!=='select_choice'&&(!$('type').value||a.type===$('type').value)&&(!$('source').value||source(a)===$('source').value));$('actions').replaceChildren(...actions.map(a=>button(actionLabel(a),()=>submit(a))));if(!actions.length)$('actions').append(node('p','当前筛选没有合法操作。','hint'));}
function updateEnd(){
    const button=$('end'),observation=message?.observation;
    const complete=Array.isArray(message?.actions)&&message.error===null;
    const actions=complete?message.actions:[];
    const ownTurn=!!observation&&!message.handoff&&observation.status==='playing'&&observation.active_player===message.seat&&!observation.pending_choice;
    const enabled=ownTurn&&complete&&actions.some(action=>action.type==='end_turn');
    const ready=!busy&&enabled&&!actions.some(action=>action.type!=='end_turn'&&action.type!=='concede');
    button.disabled=busy||!enabled;
    button.classList.toggle('ready-to-end',ready);
    button.textContent=observation&&observation.status!=='playing'?'对局结束':observation&&observation.active_player!==message.seat?'对手回合':'结束回合';
    const hint=ready?'没有其他可用操作，点击结束回合':busy?'操作处理中':message?.handoff?'请先完成座位交接':observation?.status!=='playing'?'当前无法结束回合':observation.pending_choice?'请先完成当前选择':!ownTurn?'等待对手操作':!complete?'合法操作尚未完整加载':enabled?'结束当前回合':'当前无法结束回合';
    button.title=hint;
    button.setAttribute('aria-label',button.textContent+'，'+hint);
}
function updateTestControls(){
    const enabled=!!message?.test_controls?.mana_enabled&&!busy;
    for(const id of ['test-mana','apply-mana','mana-ten'])$(id).disabled=!enabled;
    const reason=message?.test_controls?.mana_reason;
    $('mana-help').textContent=manaReasons[reason]||'同时设置可用法力和法力上限；出牌后正常扣费。';
    updateCardLabControls();
}
function closeCardLab(clear=false){
    if($('card-lab').open)$('card-lab').close();
    $('card-lab-feedback').textContent='';
    if(clear){$('card-search').value='';$('card-results').replaceChildren();$('card-lab-count').textContent='';$('card-lab-window').textContent='';}
}
async function openCardLab(){
    if(busy||!message||message.handoff)return;
    selected=null;paintSelection();hidePreview();notice('');
    $('card-lab-feedback').textContent='';$('card-lab').showModal();
    await work(async()=>{
        try{
            await loadCardCatalog();
            $('card-kind').replaceChildren(new Option('所有类型',''),...[...new Set(cardCatalog.cards.map(c=>c.type))].sort().map(t=>new Option(cardKindNames[t]||t,t)));
            $('card-lab-scope').textContent=`已接入 ${cardCatalog.total} 项实验定义，其中 ${cardCatalog.addable_count} 项可加入手牌。${cardCatalog.scope_note}`;
            renderCardCatalog();
        }catch(e){if($('card-lab').open)$('card-lab-feedback').textContent=e.message;throw e;}
    });
    if($('card-lab').open)$('card-search').focus();
}
function renderCardCatalog(){
    if(!cardCatalog)return;
    const query=$('card-search').value.trim().toLocaleLowerCase(),kind=$('card-kind').value;
    const matches=cardCatalog.cards.filter(c=>(!kind||c.type===kind)&&(!$('card-addable-only').checked||c.can_add)&&(!query||`${c.name} ${c.id} ${c.text}`.toLocaleLowerCase().includes(query)));
    $('card-lab-count').textContent=`找到 ${matches.length} 项`;
    $('card-results').replaceChildren();
    for(const c of matches){
        const tile=node('article',null,'lab-card');tile.dataset.cardId=c.id;
        const heading=node('div',null,'lab-card-heading');
        const cost=node('span',c.cost==null?'—':String(c.cost),'lab-cost');cost.title=c.cost_resource&&c.cost_resource!=='mana'?c.cost_resource:'印刷费用';
        if(artwork[c.id]){const art=node('img',null,'lab-card-portrait');art.src='/assets/'+artwork[c.id];art.alt='';art.loading='lazy';art.decoding='async';heading.append(art);}
        const title=node('div');title.append(node('h3',c.name),node('small',`${cardKindNames[c.type]||c.type} · ${c.id}`));
        heading.append(cost,title);tile.append(heading,node('p',c.text||'无印刷效果文字。','lab-card-text'));
        if(c.note){const details=node('details',null,'lab-card-note');details.append(node('summary','实验范围说明'),node('p',c.note));tile.append(details);}
        const add=button('加入手牌',()=>addTestCard(c));add.type='button';add.dataset.addCard=c.id;add.dataset.addable=String(c.can_add);add.setAttribute('aria-label',`加入手牌：${c.name}`);
        if(!c.can_add){add.textContent=handReasons[c.disabled_reason]||'不能直接加入手牌';add.title=c.disabled_reason||'';}
        tile.append(add);$('card-results').append(tile);
    }
    if(!matches.length)$('card-results').append(node('p','没有匹配项。试试其他名称或 ID，或取消「可加入手牌」筛选。尚未接入的正式卡牌不在此目录中。','lab-empty'));
    updateCardLabControls();
}
function updateCardLabControls(){
    const controls=message?.test_controls;
    $('open-card-lab').disabled=busy||!message||!!message.handoff||!controls||!Object.hasOwn(controls,'hand_enabled');
    for(const b of $('card-results').querySelectorAll('button[data-add-card]'))b.disabled=busy||!controls?.hand_enabled||b.dataset.addable!=='true';
    const own=message?.observation?.players.find(p=>p.id===message.seat);
    $('card-lab-window').textContent=own?(controls?.hand_enabled?`加入我方手牌 · 当前 ${own.hand.length} 张`:(handReasons[controls?.hand_reason]||'当前不能加入手牌。')):'';
    // Closing a read-only catalog is safe even while an accepted request finishes.
    $('close-card-lab').disabled=false;
}
async function addTestCard(c){
    if(busy||!message?.test_controls?.hand_enabled||!c.can_add)return;
    await work(async()=>{
        $('card-lab-feedback').textContent=`正在加入「${c.name}」…`;
        try{
            const data=await api('test/hand',{revision:message.revision,card_id:c.id});render(data);
            $('card-lab-feedback').textContent=`已加入「${c.name}」。可继续选牌，或返回对战从手牌打出。`;
        }catch(e){
            if(message&&!message.handoff)render(await api('view'));
            if($('card-lab').open)$('card-lab-feedback').textContent=handReasons[e.code]||e.message;
            throw e;
        }
    });
}
async function setTestMana(value){
    if(!Number.isInteger(value)||value<0||value>10)return notice(errors.invalid_mana);
    await work(async()=>{
        try {
            const data=await api('test/mana',{revision:message.revision,mana:value});
            render(data);
            $('mana-feedback').textContent=`已设为 ${value}/${value} 法力`;
        } catch(e) {
            if(message&&!message.handoff)render(await api('view'));
            throw e;
        }
    });
}
function stopBotTimer(){clearTimeout(botTimer);botTimer=null;botGeneration++;}
function updateBotControls(){
    const opponent=message?.opponent, ai=opponent?.mode==='ai';
    const failed=!!(opponent?.error||botClientError);
    if(opponent)$('opponent-mode').value=opponent.mode;
    $('opponent-mode').disabled=busy||!!message?.handoff;
    $('switch').hidden=ai;
    $('bot-control').hidden=!ai||!!message?.handoff;
    $('bot-control').textContent=pauseAfterWork?'正在暂停…':botPaused?'重试暂停':failed?'重试托管':'暂停托管';
    // Pausing is local and immediate, even while the current request animates.
    $('bot-control').disabled=pauseAfterWork||(busy&&(failed||botPaused));
}
async function setOpponent(mode){
    if(!message||message.handoff)return;
    await work(async()=>{
        try{
            const data=await api('opponent',{revision:message.revision,ticket:message.opponent.ticket,mode});
            botClientError='';botPaused=false;pauseAfterWork=false;render(data);
        }catch(e){
            botClientError=e.message;
            if(message&&!message.handoff)render(await api('view'));
            throw e;
        }
    });
}
function scheduleBot(){
    stopBotTimer();
    if(busy||botPaused||botClientError||!message||message.handoff||message.opponent?.mode!=='ai'||!message.opponent.can_step||message.opponent.error)return;
    const generation=botGeneration;
    botTimer=setTimeout(()=>{botTimer=null;if(generation===botGeneration)void stepOpponent();},450);
}
async function stepOpponent(){
    if(busy||botPaused||!message?.opponent?.can_step||message.handoff)return;
    let trace;
    await work(async()=>{
        try{
            trace=perfLog.start('opponent/step');
            const before=perfLog.stage(trace,'capture_ms',()=>capturePresentation());
            const data=await api('opponent/step',{revision:message.revision,ticket:message.opponent.ticket},trace);
            if(data.opponent_acted)await presentReply(before,data,null,trace);
            else perfLog.stage(trace,'render_ms',()=>render(data));
            if(data.opponent.error){trace.status='error';trace.error_code=data.opponent.error;notice(botErrorText(data.opponent.error));}
        }catch(e){
            if(['stale_observation','stale_opponent_step'].includes(e.code)&&message){render(await api('view'));return;}
            botClientError=e.message;notice('托管已暂停：'+e.message);
        }
    });
    if(trace)perfLog.finish(trace);
}
function botErrorText(code){return '托管已暂停：'+(errors[code]||'当前操作无法继续。可重试托管，或切换双人手动。');}
function render(data){
    releasedCardPose=null;
    cancelTabletopDrag(false);
    if(data.card_art)Object.assign(artwork,data.card_art);
    closeBranchChoice();hidePreview();clearTargetLine();selected=null;message=data;
    $('mana-feedback').textContent='';
    $('welcome').hidden=true;$('curtain').hidden=!data.handoff;$('game').hidden=!!data.handoff;
    if(data.handoff){closeCardLab(true);$('handoff-title').textContent=`请玩家${data.seat}接手`;return;}
    const o=data.observation;
    const phase=o.status!=='playing'?(o.winner?'玩家'+o.winner+'获胜':'对局结束 / 平局'):o.opening_stage&&o.opening_stage!=='complete'?'起手换牌':o.active_player===data.seat?'你的回合':data.opponent?.mode==='ai'?'电脑回合':'对手回合 · 请交接座位';
    $('status').textContent=`第 ${o.turn} 回合 · ${phase} · 座位 ${data.seat}`;
    $('test-mana').value=o.players.find(p=>p.id===data.seat).mana;
    $('players').replaceChildren(...[...o.players].sort((a,b)=>(a.id===data.seat)-(b.id===data.seat)).map(player));
    $('type').replaceChildren(new Option('所有操作',''),...Object.keys(types).map(t=>new Option(types[t],t)));
    const map=entities();$('source').replaceChildren(new Option('所有来源',''),...Object.keys(map).map(r=>new Option(ref(r),r)));
    $('action-count').textContent=`(${data.actions?.length??'未完整枚举'})`;$('fallback').hidden=!data.error;
    renderActions();renderChoice();paintSelection();
    if(!cardCatalog&&Object.values(entities()).some(card=>assemblyRecipe(card.card_id)))loadAssemblyPresentation();
    $('logs').replaceChildren(...data.events.map(e=>node('p',`${e.sequence} · ${e.kind}${e.player_id?' · 玩家'+e.player_id:''}${e.source?' · '+name(e.source):''}${e.target?' → '+name(e.target):''}${e.amount!=null?' · '+e.amount:''}`)));
    $('logs').scrollTop=$('logs').scrollHeight;$('dto').textContent=JSON.stringify(data,null,2);
    if(data.error)notice(errors[data.error]||data.error);
    updateEnd();updateTestControls();updateBotControls();
    if(data.opponent?.error)notice(botErrorText(data.opponent.error));
    if(window.parent!==window)void publishLabRender();
}
// Choice faces use only disclosed options, their public previews and printed catalog data.
function choiceFace(option,{title,text,sourceCard}={}){
    const disclosed=sourceCard||entities()[option.entity?.ref],preview=option.preview,meta=cardCatalogById.get(option.card_id);
    const face=node('article',null,'choice-card-face'),picture=node('span',null,'choice-portrait');
    if(artworkFile(option.card_id)){const img=node('img');img.src='/assets/'+artworkFile(option.card_id);img.alt='';img.draggable=false;picture.append(img);}
    else picture.append(node('span','✦','art-fallback'));
    const heading=title||preview?.display_name||meta?.name||message.names?.[option.card_id]||option.label;
    face.append(picture,node('strong',heading,'choice-card-name'));
    const copy=text??(disclosed?cardText(disclosed):meta?.text||printedText[option.card_id]||option.label);
    face.append(node('span',copy,'choice-card-text'));
    const kind=disclosed?.kind||meta?.type;
    face.append(node('small',cardKindNames[kind]||'','choice-card-type'));
    const cost=disclosed?.cost?.amount??preview?.cost??meta?.cost;
    if(cost!=null){const orb=node('span',String(cost),'cost-orb');orb.title=disclosed||preview?'当前可见费用':'印刷费用';face.append(orb);}
    const attack=disclosed?.attack??preview?.attack,health=disclosed?.health??preview?.health;
    if(kind==='minion'&&attack!=null)face.append(node('span',String(attack),'attack-orb'));
    if(kind==='minion'&&health!=null)face.append(node('span',String(health),'health-orb'));
    return face;
}
function choiceKey(c){return token+':'+message.revision+':'+c.ref;}
function updateChoiceControls(){
    const c=message?.observation?.pending_choice,state=choiceSelection;
    if(!c?.options||!$('choice').classList.contains('game-choice')||state?.key!==choiceKey(c))return;
    const count=state.refs.size,valid=count>=c.min_count&&count<=c.max_count;
    for(const input of $('choice').querySelectorAll('input'))input.disabled=busy||labReadOnly;
    for(const b of $('choice').querySelectorAll('button'))b.disabled=busy||labReadOnly||(b.dataset.choiceConfirm!=null&&!valid);
    for(const input of $('choice').querySelectorAll('input')){input.checked=state.refs.has(input.value);input.closest('.choice-option').classList.toggle('picked',input.checked);}
    const counter=$('choice').querySelector('.choice-counter');
    if(counter)counter.textContent=c.purpose==='mulligan'?`替换 ${count} 张，其余保留`:c.max_count===1?'点击一张卡牌选择':`已选 ${count} 项 · 需要 ${c.min_count}–${c.max_count} 项`;
    if(state.needsFocus&&!busy&&!labReadOnly){state.needsFocus=false;$('choice').querySelector(state.hidden?'.choice-hide':'button:not(:disabled),input:not(:disabled)')?.focus({preventScroll:true});}
}
function renderChoice(){
    const c=message.observation.pending_choice,panel=$('choice');
    panel.classList.remove('assemble-choice','assembly-hidden','game-choice','mulligan-choice','choice-hidden');
    for(const attr of ['role','aria-modal','aria-labelledby'])panel.removeAttribute(attr);
    panel.hidden=!c;panel.replaceChildren();
    if(!c){assemblySelection=null;choiceSelection=null;return;}
    if(!c.options){
        assemblySelection=null;choiceSelection=null;
        if(message.opponent?.mode==='ai'){panel.hidden=true;return;}
        panel.append(node('h2',`等待玩家${c.player_id}选择。`),button('交接座位',()=>$('switch').click()));return;
    }
    if(c.purpose==='assemble'&&c.min_count===1&&c.max_count===1&&c.options.some(option=>assemblyRecipe(option.card_id))){
        choiceSelection=null;renderAssembleChoice(c);if(!cardCatalog)loadAssemblyPresentation();return;
    }
    assemblySelection=null;
    const key=choiceKey(c),mulligan=c.purpose==='mulligan',single=!mulligan&&c.min_count===1&&c.max_count===1;
    if(choiceSelection?.key!==key)choiceSelection={key,refs:new Set(),hidden:false,needsFocus:true};
    const state=choiceSelection;
    panel.classList.add('game-choice');panel.classList.toggle('mulligan-choice',mulligan);panel.classList.toggle('choice-hidden',state.hidden);
    panel.setAttribute('role','dialog');panel.setAttribute('aria-modal',String(!state.hidden));panel.setAttribute('aria-labelledby','choice-heading');
    const heading=node('h2',mulligan?'选择起始手牌':c.prompt);heading.id='choice-heading';panel.append(heading);
    panel.append(node('p',mulligan?'点击要替换的卡牌；再次点击可保留。':single?'点击卡面完成选择。':'点击卡面选择，再确认。','choice-instruction'));
    const row=node('div',null,'choice-cards');row.style.setProperty('--choice-count',c.options.length);
    const commit=refs=>{if(!busy&&!labReadOnly&&refs.length>=c.min_count&&refs.length<=c.max_count)submit({type:'select_choice',choice:c.ref,options:refs});};
    for(const option of c.options){
        const tile=node(single?'button':'label',null,'choice-option'+(option.card_id?' has-face':' text-option'));
        tile.dataset.choiceRef=option.ref;
        if(single){tile.type='button';tile.setAttribute('aria-label',option.label);tile.onclick=()=>commit([option.ref]);}
        else{
            const input=node('input');input.type='checkbox';input.value=option.ref;input.setAttribute('aria-label',option.label);
            input.onchange=()=>{
                if(busy||labReadOnly){input.checked=state.refs.has(option.ref);return;}
                if(input.checked&&state.refs.size>=c.max_count){input.checked=false;notice(`最多选择 ${c.max_count} 项。`);return;}
                input.checked?state.refs.add(option.ref):state.refs.delete(option.ref);notice('');updateChoiceControls();
            };tile.append(input);
        }
        if(option.card_id)tile.append(choiceFace(option));else tile.append(node('strong',option.label,'choice-effect-label'));
        if(mulligan){const cross=node('span','×','mulligan-cross');cross.setAttribute('aria-hidden','true');tile.append(cross,node('span','替换','mulligan-replace'));}
        else if(!single)tile.append(node('span','✓','choice-check'));
        row.append(tile);
    }
    panel.append(row,node('p','','choice-counter'));
    if(!single){const confirm=button(mulligan?'确认起手牌':'确认选择',()=>commit(c.options.filter(o=>state.refs.has(o.ref)).map(o=>o.ref)));confirm.dataset.choiceConfirm='';panel.append(confirm);}
    const hide=button(state.hidden?'继续选择':'查看战场',()=>{
        if(busy)return;state.hidden=!state.hidden;panel.classList.toggle('choice-hidden',state.hidden);panel.setAttribute('aria-modal',String(!state.hidden));hide.textContent=state.hidden?'继续选择':'查看战场';hide.setAttribute('aria-expanded',String(!state.hidden));hide.focus({preventScroll:true});
    });hide.className='choice-hide';hide.setAttribute('aria-expanded',String(!state.hidden));panel.append(hide);
    updateChoiceControls();
    if(!cardCatalog&&choiceMetadataMessage!==message){
        const expected=message;choiceMetadataMessage=expected;
        void loadCardCatalog().then(()=>{if(message===expected&&!message.handoff)renderChoice();}).catch(()=>{});
    }
}
function assemblyChoiceKey(choice){return token+':'+message.revision+':'+choice.ref;}
function updateAssemblyControls(){
    const panel=$('choice'),choice=message?.observation?.pending_choice;
    if(!choice||!panel.classList.contains('assemble-choice'))return;
    const state=assemblySelection?.key===assemblyChoiceKey(choice)?assemblySelection:null;
    for(const half of panel.querySelectorAll('[data-assemble-half]'))half.disabled=busy||labReadOnly||!half.dataset.choiceRef;
    for(const keep of panel.querySelectorAll('.assembly-keep'))keep.disabled=busy||labReadOnly;
    const confirm=panel.querySelector('[data-assemble-confirm]');
    if(confirm)confirm.disabled=busy||labReadOnly||!state||!choice.options?.some(option=>option.ref===state.optionRef);
}
function assemblyView(){
    const choice=message?.observation?.pending_choice,state=assemblySelection;
    if(!choice?.options||choice.purpose!=='assemble'||state?.key!==assemblyChoiceKey(choice))return null;
    return {selected_option:state.optionRef,hidden:state.hidden,
        can_confirm:!busy&&!labReadOnly&&!state.hidden&&choice.options.some(option=>option.ref===state.optionRef)};
}
function renderAssembleChoice(choice,failed=false){
    const key=assemblyChoiceKey(choice),focusRef=document.activeElement?.dataset.choiceRef;
    if(assemblySelection?.key!==key)assemblySelection={key,optionRef:null,hidden:false};
    const state=assemblySelection,selectedOption=choice.options.find(option=>option.ref===state.optionRef);
    const first=choice.options.map(option=>assemblyPresentation(option.card_id)).find(Boolean);
    const primaryId=first?.recipe.primary_card_id,primary=cardCatalogById.get(primaryId);
    const primaryName=primary?.name||message.names?.[choice.options[0].card_id]||'原随从';
    const original=assemblyFragments(primaryId),selected=assemblyPresentation(selectedOption?.card_id);
    const preview=selectedOption?.preview||choice.options[0].preview;
    const panel=$('choice');panel.replaceChildren();panel.classList.add('assemble-choice');panel.classList.toggle('assembly-hidden',state.hidden);
    panel.setAttribute('role','dialog');panel.setAttribute('aria-modal',String(!state.hidden));panel.setAttribute('aria-labelledby','assemble-title');
    const heading=node('div',null,'assembly-heading'),title=node('h2','选择一项替换');title.id='assemble-title';
    heading.append(title,node('p','点选左右的一个效果，预览后完成拼装'));panel.append(heading);
    const groups=new Map();
    for(const option of choice.options){
        const recipe=assemblyRecipe(option.card_id);if(!recipe)continue;
        if(!groups.has(recipe.secondary_card_id))groups.set(recipe.secondary_card_id,{id:recipe.secondary_card_id,options:{}});
        groups.get(recipe.secondary_card_id).options[recipe.half]=option;
    }
    const donors=[...groups.values()],stage=node('div',null,'assembly-stage');
    const makeDonor=(donor,side)=>{
        if(!donor)return node('div',null,'assembly-empty');
        const material=cardCatalogById.get(donor.id),sourceName=material?.name||donor.options.top?.label.replace(/：替换上半段$/,'')||donor.options.bottom?.label.replace(/：替换下半段$/,'')||'素材';
        const fragments=assemblyFragments(donor.id),card=node('article',null,'assembly-donor '+side);card.dataset.donorId=donor.id;
        const portrait=node('div',null,'assembly-donor-portrait');
        if(artworkFile(donor.id)){const image=node('img');image.src='/assets/'+artworkFile(donor.id);image.alt='';image.draggable=false;portrait.append(image);}
        portrait.append(node('span','✦','assembly-gem'));card.append(portrait,node('strong',sourceName,'assembly-donor-name'));
        for(const half of ['top','bottom']){
            const option=donor.options[half],label=half==='top'?'上半段':'下半段';
            const text=fragments?.[half]??(cardCatalog?'此卡的'+label+'文本':'正在读取效果…');
            const effect=node('button',text||'无文本','assembly-effect'+(option?' available':' unavailable')+(option&&state.optionRef===option.ref?' selected':''));
            effect.type='button';effect.dataset.assembleHalf=half;
            if(option)effect.dataset.choiceRef=option.ref;
            effect.setAttribute('aria-label',sourceName+'的'+label+'：'+(text||'无文本'));
            effect.setAttribute('aria-pressed',String(!!option&&state.optionRef===option.ref));
            if(!option)effect.title='这半段当前不可替换';
            effect.onclick=()=>{if(!option||busy||labReadOnly)return;state.optionRef=option.ref;renderAssembleChoice(choice,failed);};
            card.append(effect);
        }
        return card;
    };
    stage.append(makeDonor(donors[0],'left'));
    const middle=node('div',null,'assembly-center-wrap');
    const main=node('article',null,'assembly-main-card');main.dataset.primaryId=primaryId||'';
    const picture=node('div',null,'assembly-main-portrait');
    if(artworkFile(primaryId)){const image=node('img');image.src='/assets/'+artworkFile(primaryId);image.alt='';image.draggable=false;picture.append(image);}
    main.append(picture,node('strong',primaryName,'assembly-main-name'));
    const effects=node('div',null,'assembly-preview-text');effects.setAttribute('aria-live','polite');
    for(const half of ['top','bottom']){
        const text=selected?.[half]??original?.[half]??(cardCatalog?'原随从的'+(half==='top'?'上半段':'下半段'):'正在读取效果…');
        const slot=node('div',text||'无文本','assembly-main-effect'+(selected?.recipe.half===half?' replaced':''));
        slot.dataset.previewHalf=half;effects.append(slot);
    }
    main.append(effects,node('span','随从','assembly-type'));
    if(preview)main.append(node('span',String(preview.cost),'assembly-cost'),node('span',String(preview.attack),'assembly-attack'),node('span',String(preview.health),'assembly-health'));
    middle.append(main);
    const confirm=node('button','拼装','assembly-confirm');confirm.type='button';confirm.dataset.assembleConfirm='';
    confirm.onclick=()=>{
        const option=choice.options.find(item=>item.ref===state.optionRef);
        if(option)submit({type:'select_choice',choice:choice.ref,options:[option.ref]});
    };
    middle.append(confirm);stage.append(middle,makeDonor(donors[1],'right'));panel.append(stage);
    const controls=node('div',null,'assembly-controls'),hide=node('button',state.hidden?'显示拼装':'隐藏','assembly-hide');hide.type='button';hide.dataset.assembleHide='';
    hide.setAttribute('aria-expanded',String(!state.hidden));
    hide.onclick=()=>{
        state.hidden=!state.hidden;panel.classList.toggle('assembly-hidden',state.hidden);panel.setAttribute('aria-modal',String(!state.hidden));
        hide.textContent=state.hidden?'显示拼装':'隐藏';hide.setAttribute('aria-expanded',String(!state.hidden));
    };
    controls.append(hide);
    for(const option of choice.options.filter(item=>!assemblyRecipe(item.card_id))){
        const keep=node('button',option.label,'assembly-keep');keep.type='button';keep.dataset.choiceRef=option.ref;
        keep.setAttribute('aria-pressed',String(state.optionRef===option.ref));keep.onclick=()=>{if(busy||labReadOnly)return;state.optionRef=option.ref;renderAssembleChoice(choice,failed);};controls.append(keep);
    }
    panel.append(controls,node('p',selectedOption?'已选择：'+selectedOption.label:'选择一个效果拼入原随从','assembly-feedback'));
    if(failed){
        const retry=node('button','卡面文字暂未加载 · 点击重试','assembly-retry');
        retry.onclick=()=>{assemblyMetadataMessage=null;loadAssemblyPresentation();};panel.append(retry);
    }
    updateAssemblyControls();
    if(focusRef)panel.querySelector('[data-choice-ref="'+focusRef+'"]')?.focus({preventScroll:true});
}
$('create').onclick=()=>work(async()=>{if(message&&!resetArmed){resetArmed=true;notice('再次点击创建 / 重置对局将重新开局。');return;}resetArmed=false;const d=await api('create',{preset:$('preset').value,opponent:$('opponent-mode').value});saveToken(d.token);botPaused=false;pauseAfterWork=false;botClientError='';render(await api('view'));});
$('opponent-mode').onchange=()=>{if(message&&!message.handoff)void setOpponent($('opponent-mode').value);};
$('bot-control').onclick=()=>{
    if(botPaused){void setOpponent('human');return;}
    if(message?.opponent?.error||botClientError){void setOpponent('ai');return;}
    botPaused=true;pauseAfterWork=busy;stopBotTimer();updateBotControls();
    if(!busy)void setOpponent('human');
};
$('mana-form').onsubmit=e=>{e.preventDefault();if($('test-mana').reportValidity())setTestMana(Number($('test-mana').value));};
$('mana-ten').onclick=()=>setTestMana(10);
$('open-card-lab').onclick=openCardLab;
$('close-card-lab').onclick=()=>closeCardLab();
$('card-search').oninput=renderCardCatalog;
$('card-kind').onchange=renderCardCatalog;
$('card-addable-only').onchange=renderCardCatalog;
$('card-lab').addEventListener('cancel',()=>{$('card-lab-feedback').textContent='';});
$('refresh').onclick=()=>work(async()=>render(await api('view')));
$('switch').onclick=()=>work(async()=>{const d=await api('handoff');saveToken(d.token);$('diagnostics').open=false;hidePreview();clearTargetLine();clearEffects();selected=null;message=null;$('players').replaceChildren();$('logs').replaceChildren();$('dto').textContent='';$('actions').replaceChildren();$('choice').replaceChildren();$('source').replaceChildren();$('type').replaceChildren();$('interaction-hint').textContent='等待接手';$('interaction-options').replaceChildren();render(d);});
$('ready').onclick=()=>work(async()=>render(await api('ready')));
$('end').onclick=()=>submit({type:'end_turn'});$('fallback').onclick=$('end').onclick;
$('source').onchange=renderActions;$('type').onchange=renderActions;
if(token)work(async()=>render(await api('view')));



// Direct interaction projects exact engine actions; it never calculates legality.
function aimFields(a){
    const fields=Array.isArray(a.targets)&&a.targets.length?a.targets.map((ref,i)=>({key:'targets.'+i,ref,label:`目标 ${i+1}`})):
        [{key:a.type==='attack'?'defender':'target',ref:a.type==='attack'?a.defender:a.target,label:'目标'}];
    for(const [i,entry] of (a.body_targets||[]).entries())fields.push({key:'body.'+entry.body,ref:entry.target,label:`效果目标 ${i+1}`});
    return fields;
}
function targetOf(a){return aimFields(a).find(f=>f.ref)?.ref;}
function aimSlots(actions){const slots=new Map();for(const a of actions)for(const f of aimFields(a))if(f.ref&&!slots.has(f.key))slots.set(f.key,{key:f.key,label:f.label});return [...slots.values()];}
function aimValue(a,slot){return slot?aimFields(a).find(f=>f.key===slot.key)?.ref||null:null;}
function selectedTarget(a){return selected?.aim?aimValue(a,selected.aim.slots[selected.aim.index]):targetOf(a);}
function simple(a){return (!a.targets||Array.isArray(a.targets))&&(!a.body_targets||Array.isArray(a.body_targets));}
function modeKey(a){return JSON.stringify([a.type,a.branch||null,a.action_id||null,a.ability_id||null,a.side||'friendly']);}
function currentActions(){return selected?selected.actions:[];}
function chooseMode(actions){if(busy)return;const positionChosen=!!selected?.positionChosen,targetChosen=!!selected?.targetChosen;if(selected)selected.aim=null;closeBranchChoice();if(actions.length===1&&immediate(actions[0])||positionChosen||targetChosen){advance(actions,positionChosen,targetChosen);return;}selected={actions};paintSelection();}
function branchLabel(a){return entities()[source(a)]?.choose_one?.find(b=>b.id===a.branch)?.label||a.branch;}
function closeBranchChoice(){const d=$('branch-choice');if(d.open)d.close();$('branch-options').replaceChildren();$('branch-title').textContent='';}
function renderBranchChoice(){
    const groups=selected?.groups;
    const handModes=groups?.some(g=>g[0].type==='use_hand_action');
    if(!groups||(!handModes&&!groups.every(g=>g[0].branch))){closeBranchChoice();return false;}
    const c=entities()[source(groups[0][0])];
    $('branch-choice').classList.toggle('hand-action-choice',!!handModes);
    $('branch-choice').querySelector('.branch-eyebrow').textContent=handModes?'手牌操作':'抉择';
    $('branch-title').textContent=name(c)+(handModes?' · 选择操作':' · 选择效果');
    $('branch-help').textContent=handModes?'选择要执行的操作；点击选项后才会支付费用。':'选择一种效果。需要目标的效果将在选择后高亮目标。';
    $('branch-options').replaceChildren(...groups.map(group=>{
        const a=group[0],b=button('',()=>chooseMode(group));b.className='branch-option';if(a.branch)b.dataset.branch=a.branch;
        b.dataset.actionType=a.type;if(a.action_id)b.dataset.actionId=a.action_id;
        if(artworkFile(c?.card_id)){const img=node('img');img.src='/assets/'+artworkFile(c.card_id);img.alt='';b.append(img);}
        if(handModes){
            const spec=c?.hand_actions?.find(s=>s.id===a.action_id);
            const kind=spec?.kind||a.action_id;
            const title=a.type==='play_card'?'直接出牌':({prepare:'预备',trade:'交易',forge:'锻造'})[kind]||types[a.type]||a.type;
            const cost=a.type==='play_card'?c?.cost:spec?.cost;
            b.append(node('strong',title),node('span',cost?`支付 ${cost.amount} ${cost.payment==='mana'?'费':cost.payment}`:'按当前费用结算','hand-action-cost'));
            const help=a.type==='play_card'?'打出这张牌；随从需继续选择入场位置。':kind==='prepare'?'现在支付预备费用并保留在手中。本回合不能出牌，之后可按减免后的费用使用。':kind==='trade'?'支付交易费用，将此牌换回牌库并抽一张牌。':kind==='forge'?'支付锻造费用，在手中升级此牌。':'执行这张手牌的主动操作。';
            b.append(node('small',help,'hand-action-help'));
        }else {b.classList.add('branch-card');b.replaceChildren(choiceFace({card_id:c.card_id,label:branchLabel(a)},{title:name(c),text:branchLabel(a),sourceCard:c}));b.setAttribute('aria-label',branchLabel(a));}
        return b;
    }));
    if(!$('branch-choice').open)$('branch-choice').showModal();
    return true;
}
function immediate(a){return !targetOf(a)&&a.position==null&&!a.magnetic_target&&simple(a)&&['play_card','use_hero_power','use_location','use_minion_ability','use_interactable','use_hand_action'].includes(a.type);}
function clickEntity(r){
    if(busy||tabletopDrag?.active||!message||message.handoff)return;
    if(selected&&!selected.groups&&!selected.positionChosen){
        const magnetic=currentActions().filter(a=>a.magnetic_target===r);
        if(magnetic.length){advance(magnetic,true);return;}
    }
    if(selected&&!selected.groups&&(selected.positionChosen||!currentActions().some(a=>a.position!=null))){
        const matches=currentActions().filter(a=>selectedTarget(a)===r);
        if(matches.length){advance(matches,selected.positionChosen,true);return;}
    }
    const own=message.observation.players.find(p=>p.id===message.seat);
    if(own.weapon?.ref===r&&(message.actions||[]).some(a=>a.type==='attack'&&a.attacker===own.hero.ref))r=own.hero.ref;
    const available=(message.actions||[]).filter(a=>source(a)===r&&simple(a));
    if(!available.length){
        const c=entities()[r];
        notice(c?.preparation&&!c.preparation.playable?'这张牌已预备，减费已经生效；本回合不能出牌，请等到下个己方回合。':selected?'这不是当前操作的合法目标。请点击高亮目标，或取消选择。':'当前没有可用操作。可悬停查看卡牌。');return;
    }
    notice('');hidePreview();
    const handModes=available.some(a=>a.type==='use_hand_action');
    if(!handModes&&available.length===1&&immediate(available[0])){submit(available[0]);return;}
    const groups=new Map();for(const a of available){const k=modeKey(a);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(a);}
    selected={actions:available,groups:handModes||groups.size>1?[...groups.values()]:null};paintSelection();
}
function advance(actions,positionChosen=selected?.positionChosen,targetChosen=false){
    // Keep the original ordered slots after filtering: even the last unique
    // legal target needs a gesture, and separate bodies may choose the same ref.
    let aim=selected?.aim||{slots:aimSlots(actions),index:0,confirmed:[]};
    if(targetChosen&&aim.index<aim.slots.length){
        const slot=aim.slots[aim.index];aim={...aim,index:aim.index+1,confirmed:[...aim.confirmed,{ref:aimValue(actions[0],slot),label:slot.label}]};
    }
    while(aim.index<aim.slots.length&&actions.every(a=>!aimValue(a,aim.slots[aim.index])))aim={...aim,index:aim.index+1};
    if(actions.length===1&&aim.index>=aim.slots.length&&(actions[0].position==null||positionChosen)){submit(actions[0]);return;}
    selected={actions,positionChosen,aim};paintSelection();
}
function positionButton(owner,index){
    const b=button('+',()=>{
        const actions=currentActions().filter(a=>a.position===index&&(a.side==='enemy'?3-message.seat:message.seat)===owner);
        if(actions.length)advance(actions,true);
    });b.className='position-slot';b.dataset.owner=owner;b.dataset.position=index;
    b.setAttribute('aria-label',`在玩家${owner}战场第${index+1}个位置出牌`);b.hidden=true;return b;
}
function paintSelection(){
    if(!selected&&!busy)releasedCardPose=null;
    clearTargetLine();hidePreview();
    const actions=currentActions();const choosingMode=!!selected?.groups;
    if(selected&&!selected.aim)selected.aim={slots:aimSlots(actions),index:0,confirmed:[]};
    $('interaction-options').replaceChildren();$('cancel-selection').hidden=!selected;
    const branchDialog=renderBranchChoice();
    const positions=!choosingMode&&!selected?.positionChosen&&actions.some(a=>a.position!=null);
    const targets=!choosingMode&&!positions?new Set(actions.map(selectedTarget).filter(Boolean)):new Set();
    document.querySelectorAll('.target-order').forEach(n=>n.remove());
    for(const n of document.querySelectorAll('.card[data-ref]')){
        const r=n.dataset.ref;
        n.classList.toggle('selected-source',!!selected&&actions.some(a=>source(a)===r));
        n.classList.toggle('valid-target',targets.has(r));
        n.classList.toggle('can-act',!selected&&(message.actions||[]).some(a=>source(a)===r&&simple(a)));
        n.classList.toggle('magnetic-host',positions&&actions.some(a=>a.magnetic_target===r));
        const ordinals=(selected?.aim?.confirmed||[]).flatMap((c,i)=>c.ref===r?[i+1]:[]);
        if(ordinals.length)n.append(node('span',ordinals.join(' · '),'target-order'));
        n.setAttribute('aria-pressed',String(!!selected&&actions.some(a=>source(a)===r)));
    }
    for(const b of document.querySelectorAll('.position-slot')){
        const matches=actions.filter(a=>a.position===Number(b.dataset.position)&&(a.side==='enemy'?3-message.seat:message.seat)===Number(b.dataset.owner));
        b.hidden=!positions||!matches.length;
        const magnetic=matches.find(a=>a.magnetic_target);b.classList.toggle('magnetic-position',!!magnetic);b.textContent=magnetic?'↯':'+';
        b.title=magnetic?'磁力合体至 '+name(entities()[magnetic.magnetic_target]):'放置随从';
    }
    if(!selected){
        const pending=message.observation.pending_choice;
        $('interaction-hint').textContent=message.opponent?.error||botClientError?'托管已暂停，可重试或切换双人手动。':pending?.player_id===message.seat?'请在选择面板完成当前选择。':message.opponent?.mode==='ai'&&message.opponent.can_step?(pending?'电脑正在完成选择…':'电脑正在操作…'):pending?'等待另一位玩家选择，请交接座位。':'拖动手牌出牌，拖随从或英雄攻击；也可点击操作。';return;
    }
    const first=actions[0];const label=name(entities()[source(first)]);
    if(choosingMode){
        $('interaction-hint').textContent=branchDialog?`已选 ${label}，请在中央选择操作或效果。`:`已选 ${label}，请选择操作 / 分支。`;
        if(!branchDialog)for(const group of selected.groups){const a=group[0];$('interaction-options').append(button((types[a.type]||a.type)+(a.branch?' · '+branchLabel(a):'')+(a.action_id?' · '+a.action_id:'')+(a.ability_id?' · '+a.ability_id:'')+(a.side?' · '+(a.side==='enemy'?'对方战场':'己方战场'):''),()=>chooseMode(group)));}
    }else if(positions){$('interaction-hint').textContent=`已选 ${label}，点击战场上的「+」选择入场位置。`;}
    else if(targets.size){drawTargetLine();const aim=selected.aim;const progress=aim.slots.length>1?` · ${aim.slots[aim.index].label}（${aim.index+1}/${aim.slots.length}）`:'';$('interaction-hint').textContent=`已选 ${label}${progress}，点击绿色高亮目标${first.type==='attack'?'进行攻击':'施放'}。`;
        // A nullable target is a distinct engine choice, not an automatic default.
        const untargeted=actions.filter(a=>!selectedTarget(a));if(untargeted.length)$('interaction-options').append(button('不选择目标',()=>advance(untargeted,selected.positionChosen,true)));
    }else if(actions.length===1){$('interaction-hint').textContent=`已选 ${label}，点击确认执行。`;$('interaction-options').append(button('确认'+(types[first.type]||'操作'),()=>submit(first)));}
    else{$('interaction-hint').textContent='该操作有额外参数，请选择具体方案。';for(const a of actions)$('interaction-options').append(button(actionLabel(a),()=>submit(a)));}
}
$('cancel-selection').onclick=()=>{selected=null;notice('');paintSelection();};
$('cancel-branch').onclick=()=>{if(!busy){selected=null;notice('');paintSelection();}};
$('branch-choice').addEventListener('cancel',e=>{e.preventDefault();if(!busy){selected=null;paintSelection();}});
document.addEventListener('keydown',e=>{
    const panel=$('choice'),modal=!panel.hidden&&panel.getAttribute('aria-modal')==='true';
    if(e.key==='Tab'&&modal){
        const controls=[...panel.querySelectorAll('button:not(:disabled),input:not(:disabled)')].filter(n=>n.getClientRects().length);
        if(controls.length){const first=controls[0],last=controls.at(-1);if(!panel.contains(document.activeElement)||e.shiftKey&&document.activeElement===first||!e.shiftKey&&document.activeElement===last){e.preventDefault();(e.shiftKey?last:first).focus({preventScroll:true});}}
    }
    if(e.key==='Escape'&&modal&&!busy){
        const hide=panel.querySelector('.choice-hide,.assembly-hide');if(hide){e.preventDefault();hide.click();return;}
    }
    if(e.key==='Escape'&&message&&!message.handoff){cancelTabletopDrag();selected=null;paintSelection();}
});

// Pointer gestures only select from this revision's player-projected actions.
// The server still owns costs, zones, placement, targeting and all outcomes.
function draggableActions(ref){
    return (message?.actions||[]).filter(a=>source(a)===ref&&simple(a)&&
        ['play_card','use_hand_action','attack','use_hero_power','use_location','use_minion_ability'].includes(a.type));
}
function handActionLabel(c,a){
    const spec=c.hand_actions?.find(s=>s.id===a.action_id),kind=spec?.kind||a.action_id;
    const title=({prepare:'预备',trade:'交易',forge:'锻造'})[kind]||'手牌操作';
    return title+(spec?.cost?` · ${spec.cost.amount}${spec.cost.payment==='mana'?'费':''}`:'');
}
function insideDrop(e,r,padding=0){return e.clientX>=r.left-padding&&e.clientX<=r.right+padding&&e.clientY>=r.top-padding&&e.clientY<=r.bottom+padding;}
function tabletopDrop(e,d){
    const hand=d.card.zone==='hand',plays=d.actions.filter(a=>a.type==='play_card');
    const deck=document.querySelector('.friendly .deck-pile');
    if(hand&&deck&&insideDrop(e,deck.getBoundingClientRect(),16)){
        const actions=d.actions.filter(a=>a.type==='use_hand_action');
        if(actions.length)return {kind:'deck',actions,element:deck,label:[...new Set(actions.map(a=>handActionLabel(d.card,a)))].join(' / ')};
        return null;
    }
    const target=document.elementFromPoint(e.clientX,e.clientY)?.closest('#players .card[data-ref]');
    if(target){
        const magnetic=plays.filter(a=>a.magnetic_target===target.dataset.ref);
        if(magnetic.length)return {kind:'magnetic',actions:magnetic,element:target,positionChosen:true,label:'松手磁力合体'};
        const actions=d.actions.filter(a=>targetOf(a)===target.dataset.ref&&a.position==null);
        if(actions.length)return {kind:'target',actions,element:target,targetChosen:true,label:actions[0].type==='attack'?'松手攻击':'松手选择目标'};
    }
    for(const board of document.querySelectorAll('#players .battle-row')){
        const r=board.getBoundingClientRect();if(!insideDrop(e,r,8))continue;
        const owner=Number(board.closest('.player').dataset.playerId);
        const placements=plays.filter(a=>a.position!=null&&(a.side==='enemy'?3-message.seat:message.seat)===owner);
        if(placements.length){
            const cards=[...board.querySelectorAll('.card[data-ref]')].map(n=>n.getBoundingClientRect());
            const index=cards.filter(b=>e.clientX>b.left+b.width/2).length;
            const actions=placements.filter(a=>a.position===index);
            if(actions.length){
                const left=cards[index-1],right=cards[index];
                const x=left&&right?(left.right+right.left)/2:left?left.right+12:right?right.left-12:r.left+r.width/2;
                return {kind:'position',actions,element:board,positionChosen:true,x,y:r.top+r.height/2,label:actions.some(a=>a.magnetic_target)?'松手磁力合体':'松手放置随从'};
            }
        }
        if(owner===message.seat){
            const actions=plays.filter(a=>a.position==null);
            if(actions.length)return {kind:'play',actions,element:board,label:actions.some(a=>targetOf(a))?'松手后选择效果或目标':'松手出牌'};
        }
    }
    return null;
}
function clearDropHighlights(){
    document.querySelectorAll('.drop-ready,.drop-hover,.drag-source').forEach(n=>n.classList.remove('drop-ready','drop-hover','drag-source'));
    $('battle-table')?.classList.remove('pointer-dragging');
}
function paintDragPointer(e,d){
    if(tabletopDrag!==d||!d.active)return;
    const base=$('battle-table').getBoundingClientRect();
    if(d.ghost){d.ghost.style.left=`${e.clientX-base.left-d.width/2}px`;d.ghost.style.top=`${e.clientY-base.top-d.height*.62}px`;}
    document.querySelectorAll('.drop-hover').forEach(n=>n.classList.remove('drop-hover'));
    const drop=tabletopDrop(e,d);d.drop=drop;
    d.ghost?.classList.toggle('drop-valid',!!drop);drop?.element.classList.add('drop-hover');
    d.hint.textContent=drop?.label||(d.card.zone==='hand'?'拖到战场或目标 · 右键取消':'拖向绿色高亮目标 · 右键取消');
    d.hint.style.left=`${Math.max(12,Math.min(base.width-220,e.clientX-base.left+18))}px`;
    d.hint.style.top=`${Math.max(12,e.clientY-base.top-30)}px`;
    d.marker.hidden=drop?.kind!=='position';
    if(drop?.kind==='position'){d.marker.style.left=`${drop.x-base.left}px`;d.marker.style.top=`${drop.y-base.top}px`;}
    if(d.actions.some(a=>targetOf(a)&&a.position==null))drawTargetLine(e,{actions:d.actions});
}
function beginTabletopDrag(e,d){
    const initial=d.element.getBoundingClientRect();d.visualScale=Math.max(1.08,Math.min(1.6,initial.height/d.element.offsetHeight));releasedCardPose=null;
    d.active=true;selected=null;closeBranchChoice();hidePreview();clearTargetLine();stopBotTimer();
    document.querySelectorAll('.selected-source,.valid-target').forEach(n=>n.classList.remove('selected-source','valid-target'));
    d.element.classList.add('drag-source','selected-source');
    d.element.setPointerCapture?.(d.pointerId);
    $('battle-table').classList.add('pointer-dragging');
    const targets=new Set([...d.actions.filter(a=>a.position==null).map(targetOf),...d.actions.map(a=>a.magnetic_target)].filter(Boolean));
    for(const n of document.querySelectorAll('#players .card[data-ref]'))n.classList.toggle('valid-target',targets.has(n.dataset.ref));
    if(d.card.zone==='hand'){
        d.width=d.element.offsetWidth;d.height=d.element.offsetHeight;
        d.ghost=node('div',null,'drag-ghost hand');
        const face=d.element.cloneNode(true);face.removeAttribute('data-ref');face.removeAttribute('id');face.removeAttribute('aria-label');face.tabIndex=-1;face.disabled=true;
        face.classList.remove('drag-source','selected-source','can-act');d.ghost.append(face);d.ghost.setAttribute('aria-hidden','true');
        d.ghost.style.width=`${d.width}px`;d.ghost.style.height=`${d.height}px`;d.ghost.style.transform=`rotate(-2deg) scale(${d.visualScale})`;$('fx-layer').append(d.ghost);
        if(d.actions.some(a=>a.type==='use_hand_action'))document.querySelector('.friendly .deck-pile')?.classList.add('drop-ready');
        for(const board of document.querySelectorAll('#players .battle-row')){
            const owner=Number(board.closest('.player').dataset.playerId);
            if(d.actions.some(a=>a.type==='play_card'&&(a.side==='enemy'?3-message.seat:message.seat)===owner))board.classList.add('drop-ready');
        }
    }
    d.marker=node('div',null,'drop-position-marker');d.marker.hidden=true;
    d.hint=node('div',null,'drag-hint');d.hint.setAttribute('role','status');$('fx-layer').append(d.marker,d.hint);
    $('interaction-hint').textContent=d.card.zone==='hand'?'拖向战场出牌；有预备、交易或锻造的卡牌可拖向己方牌库。':'拖向高亮目标，松手执行；右键或 Esc 取消。';
    paintDragPointer(e,d);
}
function cancelTabletopDrag(repaint=true,returnCard=true){
    const d=tabletopDrag;if(!d)return;
    tabletopDrag=null;cancelAnimationFrame(d.raf);
    if(d.element.hasPointerCapture?.(d.pointerId))d.element.releasePointerCapture(d.pointerId);
    clearDropHighlights();d.marker?.remove();d.hint?.remove();clearTargetLine();
    if(d.active){
        dragClickUntil=performance.now()+350;dragClickRef=d.card.ref;
        if(d.ghost&&returnCard&&d.element.isConnected){
            const to=d.element.getBoundingClientRect(),from=d.ghost.getBoundingClientRect();
            void animateElement(d.ghost,[{transform:`rotate(-2deg) scale(${d.visualScale})`,opacity:1},{transform:`translate(${to.left-from.left}px,${to.top-from.top}px) scale(1)`,opacity:.2}],{duration:160}).finally(()=>d.ghost.remove());
        }else d.ghost?.remove();
        if(repaint&&message&&!message.handoff&&!busy){selected=null;paintSelection();scheduleBot();}
    }
}
function finishTabletopDrop(e){
    const d=tabletopDrag;if(!d||d.pointerId!==e.pointerId)return;
    if(!d.active){cancelTabletopDrag(false);return;}
    e.preventDefault();const drop=tabletopDrop(e,d),fresh=d.revision===message?.revision;
    if(drop&&fresh&&d.ghost){const r=d.ghost.getBoundingClientRect(),base=$('fx-layer').getBoundingClientRect();releasedCardPose={ref:d.card.ref,revision:d.revision,x:r.left+r.width/2-base.left,y:r.top+r.height/2-base.top,width:r.width,height:r.height};}
    cancelTabletopDrag(false,!drop||!fresh);
    if(!drop||!fresh){selected=null;paintSelection();scheduleBot();return;}
    notice('');
    const groups=new Map();for(const a of drop.actions){const key=modeKey(a);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(a);}
    if(groups.size>1){
        selected={actions:drop.actions,groups:[...groups.values()],positionChosen:!!drop.positionChosen,targetChosen:!!drop.targetChosen};paintSelection();
    }else advance(drop.actions,!!drop.positionChosen,!!drop.targetChosen);
}
document.addEventListener('pointerdown',e=>{
    if(e.button!==0||e.isPrimary===false||busy||labReadOnly||!message||message.handoff||tabletopDrag)return;
    const element=e.target.closest('#players .card[data-ref]');if(!element)return;
    // A click on a target in an existing selection retains its click semantics.
    if(selected&&currentActions().some(a=>selectedTarget(a)===element.dataset.ref||a.magnetic_target===element.dataset.ref))return;
    const actions=draggableActions(element.dataset.ref);if(!actions.length)return;
    const card=entities()[element.dataset.ref];if(!card)return;
    tabletopDrag={pointerId:e.pointerId,startX:e.clientX,startY:e.clientY,element,card,actions,revision:message.revision,active:false};
});
document.addEventListener('pointermove',e=>{
    const d=tabletopDrag;if(!d||d.pointerId!==e.pointerId)return;
    if(!d.active&&Math.hypot(e.clientX-d.startX,e.clientY-d.startY)<7)return;
    e.preventDefault();if(!d.active)beginTabletopDrag(e,d);
    cancelAnimationFrame(d.raf);d.raf=requestAnimationFrame(()=>paintDragPointer(e,d));
},{passive:false});
document.addEventListener('pointerup',finishTabletopDrop);
document.addEventListener('pointercancel',()=>cancelTabletopDrag());
document.addEventListener('lostpointercapture',e=>{if(tabletopDrag?.active&&tabletopDrag.pointerId===e.pointerId)cancelTabletopDrag();});
document.addEventListener('click',e=>{if(e.detail&&performance.now()<dragClickUntil&&e.target.closest('#players .card[data-ref]')?.dataset.ref===dragClickRef){e.preventDefault();e.stopImmediatePropagation();}},true);
document.addEventListener('contextmenu',e=>{if(tabletopDrag?.active){e.preventDefault();cancelTabletopDrag();}},true);
window.addEventListener('blur',()=>cancelTabletopDrag());
document.addEventListener('visibilitychange',()=>{if(document.hidden)cancelTabletopDrag();});

// Test automation reads the same seat-limited view as the tabletop.
window.render_game_to_text=()=>{
    if(!message||message.handoff)return JSON.stringify({mode:message?.handoff?'handoff':'welcome'});
    const o=message.observation;
    const visibleCard=c=>c&&({name:name(c),ref:c.ref,kind:c.kind,cost:c.cost?.amount,attack:c.attack,health:c.health,armor:c.armor,keywords:c.keywords,durability:c.durability,location:c.location,dormancy:c.dormancy,preparation:c.preparation,imbue_level:powerImbue(c)?.level,text:cardText(c)});
    return JSON.stringify({mode:'battle',seat:message.seat,turn:o.turn,active_player:o.active_player,status:o.status,
        players:o.players.map(p=>({id:p.id,mana:p.mana,max_mana:p.max_mana,deck_count:p.deck_count,imbue:p.imbue,hero:visibleCard(p.hero),hero_power:visibleCard(p.hero_power),board:p.board.map(visibleCard),hand:p.hand.map(c=>c.card_id?visibleCard(c):{hidden:true})})),
        pending_choice:o.pending_choice,choice_selection:choiceSelection&&{refs:[...choiceSelection.refs],hidden:choiceSelection.hidden},assembly:assemblyView(),interaction:$('interaction-hint').textContent,selection:selected&&{source:source(selected.actions[0]),target_step:selected.aim?.index||0,target_total:selected.aim?.slots.length||0,confirmed:selected.aim?.confirmed.map(c=>c.ref)||[]},drag:tabletopDrag?.active?{source:tabletopDrag.card.ref,drop:tabletopDrag.drop?.kind||null}:null,branch_choice:{open:$('branch-choice').open,options:[...$('branch-options').children].map(n=>({id:n.dataset.branch,label:n.textContent}))},mana_enabled:message.test_controls?.mana_enabled,
        card_lab:{open:$('card-lab').open,hand_enabled:message.test_controls?.hand_enabled,query:$('card-search').value,results:$('card-lab-count').textContent,feedback:$('card-lab-feedback').textContent},
        opponent:message.opponent&&{mode:message.opponent.mode,seat:message.opponent.seat,can_step:message.opponent.can_step,error:message.opponent.error,paused:botPaused},
        presentation:{phase:document.body.dataset.presentationPhase||'idle',effects:[...document.querySelectorAll('#fx-layer [data-fx-kind]')].map(n=>({kind:n.dataset.fxKind,ref:n.dataset.fxRef||null,amount:n.dataset.fxAmount?Number(n.dataset.fxAmount):null}))},diagnostic_open:$('diagnostics').open,error:$('error').textContent});
};
// Deterministic presentation hook; rules remain driven solely by server replies.
window.advanceTime=async()=>{for(const animation of [...runningAnimations])animation.finish();await Promise.resolve();};

// The workbench embeds this exact battle UI. Only this same-origin parent can
// load its new test session or a read-only, player-projected inspection frame.
function auditLabUI(){
    const issues=[];let checked=0,missingArt=0;
    if(!message?.observation)return{passed:false,checked:0,issues:['没有玩家画面。'],missing_art:0};
    for(const p of message.observation.players){
        const cards=[p.hero,p.hero_power,...p.additional_hero_powers,p.weapon,...p.board,...p.secrets,...p.quests,...p.pending_plays,...(p.id===message.seat?p.hand:[])].filter(c=>c?.card_id&&c?.ref);
        for(const c of cards){
            checked++;const n=document.querySelector('#players .card[data-ref="'+CSS.escape(c.ref)+'"]');
            if(!n){issues.push(name(c)+'：未显示卡面');continue;}
            const value=(selector,expected)=>{if(expected==null)return;const actual=n.querySelector(selector)?.textContent;if(actual!==String(expected))issues.push(name(c)+'：'+selector+' 显示 '+actual+'，应为 '+expected);};
            value('.card-name',name(c));
            if(c.cost)value('.cost-orb',c.cost.amount);
            if(['minion','weapon'].includes(c.kind)||c.kind==='hero'&&c.attack>0)value('.attack-orb',c.attack);
            if(['hero','minion'].includes(c.kind))value('.health-orb',c.health);
            if(['weapon','location'].includes(c.kind))value('.durability-orb',c.durability);
            if(c.kind==='minion'&&(c.keywords||[]).includes('taunt')&&!n.querySelector('.taunt-badge'))issues.push(name(c)+'：缺少嘲讽标记');
            if(!n.querySelector('.portrait'))missingArt++;
            if(n.getBoundingClientRect().width<1)issues.push(name(c)+'：卡面尺寸不可见');
        }
    }
    return{passed:issues.length===0,checked,issues,missing_art:missingArt};
}
async function publishLabRender(){
    const request=labRequest,current=message;
    if(labReadOnly){document.querySelectorAll('button,input,select').forEach(n=>n.disabled=true);notice('自动巡检快照。请在工作台点击「创建测试局面」进行手动操作。');}
    await Promise.all([...document.querySelectorAll('#players img')].map(img=>img.decode?.().catch(()=>{})));
    await new Promise(resolve=>requestAnimationFrame(resolve));
    if(current!==message)return;
    const audit=auditLabUI();
    if(!labReadOnly)window.parent.postMessage({type:'lab:state',data:message,token},location.origin);
    window.parent.postMessage({type:'lab:rendered',request,audit},location.origin);
}
window.addEventListener('message',async e=>{
    if(window.parent===window||e.origin!==location.origin||e.source!==window.parent)return;
    const d=e.data;if(!d||!['lab:load','lab:preview'].includes(d.type)||busy)return;
    labRequest=d.request;stopBotTimer();
    if(d.type==='lab:preview'){
        if(!d.data?.observation)return;
        labReadOnly=true;saveToken('');render(d.data);
    }else if(typeof d.token==='string'){
        labReadOnly=false;saveToken(d.token);botPaused=true;
        await work(async()=>render(await api('view')));
    }
});
if(window.parent!==window)window.parent.postMessage({type:'lab:ready'},location.origin);

function hidePreview(){
    clearTimeout(previewTimer);previewTimer=null;
    if($('card-preview')){$('card-preview').hidden=true;$('card-preview').replaceChildren();}
}
function schedulePreview(c,anchor){
    hidePreview();
    // Hand cards enlarge in their own fan instead of creating a second card.
    if(anchor.closest('#players .hand'))return;
    if(busy||selected||tabletopDrag?.active||!c.card_id)return;
    previewTimer=setTimeout(()=>{
        const panel=$('card-preview');
        if(!panel||!anchor.isConnected||!message||message.handoff||busy||selected||tabletopDrag?.active)return;
        const clone=anchor.cloneNode(true);clone.removeAttribute('data-ref');clone.removeAttribute('aria-pressed');
        clone.className='card preview-card';clone.tabIndex=-1;clone.disabled=false;
        panel.replaceChildren(clone);panel.hidden=false;
        const rect=anchor.getBoundingClientRect(),size=panel.getBoundingClientRect();
        const preferred=rect.left>innerWidth/2?rect.left-size.width-18:rect.right+18;
        panel.style.left=`${Math.max(8,Math.min(innerWidth-size.width-8,preferred))}px`;
        panel.style.top=`${Math.max(56,Math.min(innerHeight-size.height-8,rect.top-size.height/3))}px`;
    },280);
}
function clearTargetLine(){if($('target-line')){$('target-line').setAttribute('hidden','');$('target-line').replaceChildren();}}
function drawTargetLine(pointer,selection=selected){
    const svg=$('target-line');
    if(!svg||!selection||selection.groups||!document.querySelector('.valid-target'))return;
    const origin=document.querySelector('.selected-source');if(!origin)return;
    const r=origin.getBoundingClientRect();
    // A hidden SVG has no layout until shown.
    svg.removeAttribute('hidden');
    const b=svg.getBoundingClientRect();
    const start={x:r.left+r.width/2-b.left,y:r.top+r.height/2-b.top};
    const target=pointer||{clientX:r.left+r.width/2,clientY:r.top-65};
    const end={x:Math.max(0,Math.min(b.width,target.clientX-b.left)),y:Math.max(0,Math.min(b.height,target.clientY-b.top))};
    svg.setAttribute('viewBox',`0 0 ${b.width} ${b.height}`);
    const ns='http://www.w3.org/2000/svg';
    const path=document.createElementNS(ns,'path');path.setAttribute('class','aim-line');
    path.setAttribute('d',`M ${start.x} ${start.y} Q ${start.x} ${(start.y+end.y)/2} ${end.x} ${end.y}`);
    path.setAttribute('fill','none');path.setAttribute('stroke','#dd3d30');path.setAttribute('stroke-width','7');
    const angle=Math.atan2(end.y-start.y,end.x-start.x),len=20;
    const head=document.createElementNS(ns,'path');head.setAttribute('fill','#f44734');
    head.setAttribute('d',`M ${end.x} ${end.y} L ${end.x-len*Math.cos(angle-.45)} ${end.y-len*Math.sin(angle-.45)} L ${end.x-len*Math.cos(angle+.45)} ${end.y-len*Math.sin(angle+.45)} Z`);
    svg.replaceChildren(path,head);
}
document.addEventListener('pointermove',e=>{
    if(selected&&!busy&&!tabletopDrag?.active)drawTargetLine(e);
});
document.addEventListener('contextmenu',e=>{
    if(selected&&e.target.closest('#battle-table')){e.preventDefault();selected=null;paintSelection();notice('');}
});
window.addEventListener('resize',()=>{releasedCardPose=null;cancelTabletopDrag();hidePreview();clearTargetLine();if(busy)clearEffects();});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&busy)clearEffects();});
function clearEffects(){
    presentationEpoch++;
    for(const animation of runningAnimations)animation.cancel();runningAnimations.clear();
    $('fx-layer')?.replaceChildren();
}
const motionPreference=window.matchMedia('(prefers-reduced-motion: reduce)');
motionPreference.addEventListener('change',()=>{if(motionPreference.matches)clearEffects();});
function reducedMotion(){return motionPreference.matches;}
function animateElement(el,keyframes,options={}){
    if(!el||reducedMotion()||!el.animate)return Promise.resolve();
    const animation=el.animate(keyframes,{duration:280,easing:'ease-out',...options});
    runningAnimations.add(animation);
    return animation.finished.catch(()=>{}).finally(()=>runningAnimations.delete(animation));
}
function visualFace(el){
    const face=el.cloneNode(true);
    for(const n of [face,...face.querySelectorAll('[id],[data-ref],[data-fx-ref]')]){n.removeAttribute('id');n.removeAttribute('data-ref');n.removeAttribute('data-fx-ref');}
    face.querySelectorAll('.target-order').forEach(n=>n.remove());face.classList.remove('can-act','selected-source','valid-target','drag-source','magnetic-host');
    face.removeAttribute('aria-label');face.removeAttribute('aria-pressed');face.tabIndex=-1;face.disabled=true;
    face.style.visibility='';face.style.transform='';face.style.translate='';face.style.opacity='1';return face;
}
function capturePresentation(){
    const base=$('fx-layer').getBoundingClientRect(),cards={},decks={},hands={},boards={};
    const point=el=>{const r=el.getBoundingClientRect();return {el,x:r.left+r.width/2-base.left,y:r.top+r.height/2-base.top,width:r.width,height:r.height};};
    for(const el of document.querySelectorAll('#players .card[data-ref],#players .card-back[data-ref]')){
        const back=el.classList.contains('card-back'),p=point(el);p.ref=el.dataset.ref;p.owner=Number(el.closest('.player').dataset.playerId);
        p.zone=back?'hand':el.dataset.zone;p.back=back;p.face=visualFace(el);p.naturalWidth=el.offsetWidth;p.naturalHeight=el.offsetHeight;cards[p.ref]=p;
    }
    for(const section of document.querySelectorAll('#players .player')){
        const id=Number(section.dataset.playerId);decks[id]=point(section.querySelector('.deck-pile'));
        hands[id]=point(section.querySelector('.hand,.opponent-hand'));boards[id]=point(section.querySelector('.battle-row'));
    }
    const frozen=[...document.querySelectorAll('#players .entity-wrap,#players .hand,#players .card')].map(el=>{
        const css=getComputedStyle(el);return {el,transform:css.transform,translate:css.translate,zIndex:css.zIndex};
    });
    return {cards,decks,hands,boards,frozen,entities:entities(),observation:message.observation,epoch:presentationEpoch,
        fx:{moved:new Set(),healthSeen:new Set(),deadSeen:new Set(),deathTasks:[]}};
}
function recentEvents(before,data){return (data.events||[]).filter(e=>e.sequence>before.observation.event_cursor);}
function motionCurrent(before){return before.epoch===presentationEpoch&&!reducedMotion();}
function setFx(el,kind,ref,amount){el.dataset.fxKind=kind;if(ref)el.dataset.fxRef=ref;if(amount!=null)el.dataset.fxAmount=amount;return el;}
function cardGhost(point,kind,ref,backOnly=false){
    const ghost=node('div',null,'fx-card '+(point.zone==='board'?'battle-row':point.zone==='hero'?'hero-slot':'hand'));
    ghost.setAttribute('aria-hidden','true');setFx(ghost,kind,ref);
    const w=point.naturalWidth||point.width||80,h=point.naturalHeight||point.height||112;
    Object.assign(ghost.style,{left:`${point.x-w/2}px`,top:`${point.y-h/2}px`,width:`${w}px`,height:`${h}px`});
    if(!backOnly&&point.face)ghost.append(visualFace(point.face));
    const back=node('div',null,'fx-card-back');ghost.append(back);ghost.classList.toggle('back-only',backOnly||point.back);$('fx-layer').append(ghost);
    return {ghost,w,h};
}
async function flyCard(before,face,from,to,kind,{flip=false,reveal=false,ref=face.ref,delay=0,fade=false}={}){
    if(!motionCurrent(before)||!from||!to)return;
    const {ghost,w,h}=cardGhost({...face,x:from.x,y:from.y},kind,ref,face.back);
    const start=Math.min(from.width/w,from.height/h),end=Math.min(to.width/w,to.height/h);
    const transform=(x,y,s,turn=0)=>`translate(${x}px,${y}px) scale(${s}) rotateY(${turn}deg)`;
    try{await animateElement(ghost,[
        {transform:transform(0,0,start,reveal?180:0),opacity:.85},
        {transform:transform((to.x-from.x)*.6,(to.y-from.y)*.6-15,(start+end)/2,(flip||reveal)?90:0),opacity:1,offset:.55},
        {transform:transform(to.x-from.x,to.y-from.y,end,flip&&!face.back?180:0),opacity:fade?0:1}
    ],{duration:230,delay,easing:'cubic-bezier(.25,.7,.2,1)',fill:'forwards'});}finally{ghost.remove();}
}
function waitingCard(before,a){
    const from=before.cards[source(a)];if(!before.release||!from||reducedMotion())return null;
    const pose=before.release,{ghost}=cardGhost({...from,...pose},'waiting',from.ref,from.back);
    const scale=Math.min(pose.width/(from.naturalWidth||from.width),pose.height/(from.naturalHeight||from.height));ghost.style.transform=`scale(${scale})`;
    ghost.append(node('span','结算中','fx-wait-label'));const opacity=from.el.style.opacity;from.el.style.opacity='.18';
    let done=false;return ()=>{if(done)return;done=true;ghost.remove();from.el.style.opacity=opacity;};
}
async function presentReply(before,data,a,trace){
    const moving=motionCurrent(before),players=$('players'),previousVisibility=players.style.visibility;
    let snapshot;
    if(moving){
        snapshot=node('div',null,'fx-previous-players');snapshot.setAttribute('aria-hidden','true');
        for(const row of before.frozen){row.el.style.transform=row.transform;row.el.style.translate=row.translate;row.el.style.zIndex=row.zIndex;}
        snapshot.append(...players.childNodes);
        for(const n of snapshot.querySelectorAll('[data-ref]')){n.dataset.fxRef=n.dataset.ref;n.removeAttribute('data-ref');n.onclick=null;}
        snapshot.querySelectorAll('.target-order').forEach(n=>n.remove());
        snapshot.querySelectorAll('.selected-source,.valid-target').forEach(n=>n.classList.remove('selected-source','valid-target'));
        players.style.visibility='hidden';$('fx-layer').append(snapshot);document.body.dataset.presentationPhase='intent';
    }
    try{
        perfLog.stage(trace,'render_ms',()=>render(data));
        if(!moving)return;
        const after=capturePresentation();before.after=after;
        await perfLog.stage(trace,'intent_ms',()=>animateIntent(a,before,data,after));
        snapshot.remove();players.style.visibility=previousVisibility;document.body.dataset.presentationPhase='outcome';
        if(motionCurrent(before))await perfLog.stage(trace,'outcome_ms',()=>animateOutcome(before,data,a,after));
    }finally{snapshot?.remove();players.style.visibility=previousVisibility;document.body.dataset.presentationPhase=busy?'request':'idle';}
}
function actionPresentation(a,before,data){
    const events=recentEvents(before,data),commit=events.find(e=>e.kind==='card_committed'),hand=events.find(e=>['card_prepared','card_forged','card_traded'].includes(e.kind));
    if(hand&&(a?.type==='use_hand_action'||(!a&&!commit)))return {kind:'hand',operation:({card_prepared:'prepare',card_forged:'forge',card_traded:'trade'})[hand.kind],
        ref:a?.type==='use_hand_action'?a.card:(hand.target?.ref||hand.source?.ref||events.find(e=>e.kind==='trade_started')?.source?.ref),player:hand.player_id};
    if(a?.type==='play_card'||commit)return {kind:'play',ref:a?.card||commit?.source?.ref,player:a?before.observation.active_player:commit.player_id,
        cardId:commit?.source?.card_id,targets:a?[...new Set(aimFields(a).map(f=>f.ref).filter(Boolean))]:[...new Set(events.filter(e=>['spell_cast_started','damage_dealt','healed'].includes(e.kind)).map(e=>e.target?.ref).filter(Boolean))],magnetic:a?.magnetic_target};
    const power=events.find(e=>['hero_power_started','hero_power_trigger_started','minion_ability_started'].includes(e.kind));
    return {kind:'ability',ref:source(a||{})||power?.source?.ref||(before.observation.pending_choice?.purpose!=='mulligan'?before.observation.pending_choice?.source?.ref:null),player:power?.player_id,
        targets:a?[...new Set(aimFields(a).map(f=>f.ref).filter(Boolean))]:[...new Set(events.filter(e=>['damage_dealt','healed'].includes(e.kind)).map(e=>e.target?.ref).filter(Boolean))]};
}
function healthFeedback(before,events){
    if(!motionCurrent(before))return;
    const groups=new Map();
    for(const e of events){
        if(before.fx.healthSeen.has(e.sequence))continue;
        before.fx.healthSeen.add(e.sequence);
        const ref=e.target?.ref,at=before.cards[ref]||before.after?.cards[ref];if(!at)continue;
        if(e.kind==='shield_lost'){
            at.el.querySelector('.divine-bubble')?.remove();const ring=setFx(effectNode('fx-shield-break',at),'shield-break',ref);
            void animateElement(ring,[{transform:'translate(-50%,-50%) scale(.75)',opacity:1},{transform:'translate(-50%,-50%) scale(1.5) rotate(25deg)',opacity:0}],{duration:280}).finally(()=>ring.remove());
        }
        const kind=({damage_dealt:'damage',health_lost:'health-loss',healed:'heal',armor_gained:'armor'})[e.kind];
        if(!kind||!(e.amount>0))continue;
        const key=ref+':'+kind;if(!groups.has(key))groups.set(key,{ref,at,kind,amount:0});groups.get(key).amount+=e.amount;
    }
    const offsets=new Map();
    for(const {ref,at,kind,amount} of groups.values()){
        const offset=offsets.get(ref)||0;offsets.set(ref,offset+1);
        const number=setFx(effectNode('fx-number'+(kind==='heal'?' healing':kind==='armor'?' armor':''),{x:at.x+offset*12,y:at.y-offset*20},(kind==='damage'||kind==='health-loss'?'-':'+')+amount),kind,ref,amount);
        void animateElement(number,[{transform:'translate(-50%,-25%) scale(.6)',opacity:0},{transform:'translate(-50%,-60%) scale(1.15)',opacity:1,offset:.2},{transform:'translate(-50%,-130%) scale(1)',opacity:0}],{duration:590}).finally(()=>number.remove());
    }
}
async function deathFeedback(before,events){
    if(!motionCurrent(before))return;
    await Promise.all(events.filter(e=>e.kind==='minion_died'||e.kind==='location_destroyed'||e.kind==='weapon_destroyed').map(async e=>{
        const ref=e.target?.ref||e.source?.ref,at=before.cards[ref];if(!at||before.fx.deadSeen.has(ref))return;
        before.fx.deadSeen.add(ref);const burst=setFx(effectNode('fx-death-burst',at),'death',ref);
        try{await Promise.all([
            animateElement(at.el,[{filter:'brightness(1.7)',opacity:1},{filter:'grayscale(1) brightness(.3)',transform:'translateY(12px) scale(.7)',opacity:0}],{duration:190,fill:'forwards'}),
            animateElement(burst,[{transform:'translate(-50%,-50%) scale(.3)',opacity:.9},{transform:'translate(-50%,-50%) scale(1.4)',opacity:0}],{duration:230})
        ]);}finally{at.el.style.visibility='hidden';burst.remove();}
    }));
}
function effectNode(cls,point,text){
    if(!$('fx-layer'))return null;
    const el=node('span',text,cls);el.style.left=`${point.x}px`;el.style.top=`${point.y}px`;
    if(cls==='fx-turn-banner'){el.style.left='50%';el.style.top='43%';}
    $('fx-layer').append(el);return el;
}
function completedAttacks(before,data){
    return (data.events||[]).filter(e=>e.sequence>before.observation.event_cursor&&e.kind==='attack_finished'&&e.source?.ref&&e.target?.ref).sort((a,b)=>a.sequence-b.sequence);
}
async function animateAttack(from,to,{before,onImpact=()=>{},dies=false}={}){
    if(!from||!to||!from.el.isConnected||!to.el.isConnected||reducedMotion()){onImpact();return;}
    const distance=Math.hypot(to.x-from.x,to.y-from.y);if(distance<1)return;
    const ux=(to.x-from.x)/distance,uy=(to.y-from.y)/distance;
    const travel=Math.max(0,distance-Math.min(32,(from.height+to.height)*.18)),dx=ux*travel,dy=uy*travel;
    const ghost=setFx(node('div',null,'fx-attacker '+(from.el.dataset.kind==='hero'?'hero-slot':'battle-row')),'attack',from.ref);
    const clone=from.el.cloneNode(true);clone.removeAttribute('data-ref');clone.removeAttribute('id');clone.removeAttribute('aria-label');
    clone.classList.remove('can-act','selected-source','valid-target');clone.tabIndex=-1;clone.disabled=true;
    ghost.setAttribute('aria-hidden','true');ghost.dataset.attackPhase='windup';ghost.append(clone);
    Object.assign(ghost.style,{left:`${from.x-from.width/2}px`,top:`${from.y-from.height/2}px`,width:`${from.width}px`,height:`${from.height}px`});
    $('fx-layer').append(ghost);
    const trail=effectNode('fx-attack-trail',from),angle=Math.atan2(uy,ux)*180/Math.PI;
    trail.style.width=`${travel}px`;trail.style.transform=`translateY(-50%) rotate(${angle}deg)`;
    const visibility=from.el.style.visibility;from.el.style.visibility='hidden';
    const home='translate(0,0) scale(1)',windup=`translate(${-ux*11}px,${-uy*11}px) scale(1.1)`,contact=`translate(${dx}px,${dy}px) scale(1.06)`;
    let impact;
    try{
        await animateElement(ghost,[{transform:home},{transform:windup}],{duration:85,easing:'ease-out',fill:'forwards'});
        if(before&&!motionCurrent(before))return;
        ghost.dataset.attackPhase='lunge';
        await Promise.all([
            animateElement(ghost,[{transform:windup},{transform:contact}],{duration:110,easing:'cubic-bezier(.6,0,1,.45)',fill:'forwards'}),
            animateElement(trail,[{opacity:0},{opacity:.85,offset:.6},{opacity:.25}],{duration:110,fill:'forwards'})
        ]);
        if(before&&!motionCurrent(before))return;
        ghost.dataset.attackPhase='impact';impact=effectNode('fx-impact',to);
        if(dies)before?.fx.deadSeen.add(from.ref);onImpact();
        const hit=Promise.all([
            animateElement(impact,[{transform:'translate(-50%,-50%) scale(.25)',opacity:0},{transform:'translate(-50%,-50%) scale(1.12)',opacity:1,offset:.25},{transform:'translate(-50%,-50%) scale(1.45)',opacity:0}],{duration:185}),
            animateElement(to.el,[{transform:'translate(0,0)',filter:'brightness(1)'},{transform:`translate(${ux*8}px,${uy*8}px) rotate(3deg)`,filter:'brightness(1.7)',offset:.3},{transform:'translate(0,0)',filter:'brightness(1)'}],{duration:165}),
            animateElement(trail,[{opacity:.25},{opacity:0}],{duration:100,fill:'forwards'})
        ]);
        await animateElement(ghost,[{transform:contact,filter:'brightness(1.2)'},{transform:contact,filter:'brightness(1)'}],{duration:35,fill:'forwards'});
        if(before&&!motionCurrent(before))return;
        if(dies){
            ghost.dataset.attackPhase='death';setFx(ghost,'death',from.ref);
            await animateElement(ghost,[{transform:contact,opacity:1},{transform:`translate(${dx}px,${dy+14}px) scale(.55)`,filter:'grayscale(1)',opacity:0}],{duration:160,fill:'forwards'});return;
        }
        ghost.dataset.attackPhase='return';
        await Promise.all([hit,animateElement(ghost,[{transform:contact},{transform:'translate(0,0) scale(.97)',offset:.85},{transform:home}],{duration:150,easing:'ease-out',fill:'forwards'})]);
    }finally{
        from.el.style.visibility=dies?'hidden':visibility;ghost.remove();trail?.remove();impact?.remove();
    }
}
async function animateIntent(a,before,data,after){
    if(!motionCurrent(before))return;
    const events=recentEvents(before,data),descriptor=actionPresentation(a,before,data);before.fx.action=descriptor;
    let origin=before.cards[descriptor.ref];
    if(descriptor.kind==='hand'){
        const deck=before.decks[descriptor.player],from=origin||{...before.hands[descriptor.player],width:deck?.width||70,height:deck?.height||100,back:true,zone:'hand'};
        if(deck){
            if(origin)origin.el.style.visibility='hidden';
            await flyCard(before,from,before.release||from,deck,descriptor.operation+'-out',{flip:!from.back,ref:descriptor.ref});
            if(motionCurrent(before)){
                const glow=setFx(effectNode('fx-deck-glow '+descriptor.operation,deck,({prepare:'预备',forge:'锻造',trade:'交易'})[descriptor.operation]),descriptor.operation,descriptor.ref);
                void animateElement(glow,[{opacity:0,transform:'translate(-50%,-50%) scale(.75)'},{opacity:1,offset:.25},{opacity:0,transform:'translate(-50%,-50%) scale(1.3)'}],{duration:280}).finally(()=>glow.remove());
            }
        }
    }else if(descriptor.kind==='play'){
        const player=descriptor.player,stage=before.boards[player];
        const destination=after.cards[descriptor.magnetic||descriptor.ref]||{...stage,width:95,height:130};
        if(origin){
            let face=origin;
            const disclosed=after.entities[descriptor.ref];
            if(origin.back&&(disclosed?.card_id||descriptor.cardId)){
                const proxy={...(disclosed||{}),card_id:disclosed?.card_id||descriptor.cardId,ref:'cosmetic',kind:disclosed?.kind||'spell',zone:'hand'};
                face={...origin,face:visualFace(card(proxy).querySelector('.card')),back:false};
            }
            origin.el.style.visibility='hidden';
            await flyCard(before,face,before.release||origin,destination,descriptor.magnetic?'magnetic':'play',{fade:!!after.cards[descriptor.ref],ref:descriptor.ref});
            before.fx.moved.add(descriptor.ref);origin=destination;
        }
        if(!motionCurrent(before))return;
        if(events.some(e=>e.kind==='spell_countered'||e.kind==='minion_countered')){
            const fizzle=setFx(effectNode('fx-fizzle',destination,'已反制'),'countered',descriptor.ref);
            await animateElement(fizzle,[{opacity:1,transform:'translate(-50%,-50%) scale(1)'},{opacity:0,transform:'translate(-50%,-50%) scale(.4)'}],{duration:180}).finally(()=>fizzle.remove());
        }else await projectileFeedback(before,origin,descriptor.targets||[]);
    }else if(a?.type!=='attack'){
        if(origin)await Promise.all([animateElement(origin.el,[{filter:'brightness(1)'},{filter:'brightness(1.7)',offset:.4},{filter:'brightness(1)'}],{duration:180}),projectileFeedback(before,origin,descriptor.targets||[])]);
    }
    if(!motionCurrent(before))return;
    let cursor=before.observation.event_cursor;
    for(const event of completedAttacks(before,data)){
        if(!motionCurrent(before))return;
        const window=events.filter(e=>e.sequence>cursor&&e.sequence<=event.sequence);
        const dies=window.some(e=>e.kind==='minion_died'&&(e.target?.ref||e.source?.ref)===event.source.ref);
        await animateAttack(before.cards[event.source.ref]||after.cards[event.source.ref],before.cards[event.target.ref]||after.cards[event.target.ref],{
            before,dies,onImpact:()=>{healthFeedback(before,window);before.fx.deathTasks.push(deathFeedback(before,window));}
        });cursor=event.sequence;
    }
    healthFeedback(before,events);await Promise.all([...before.fx.deathTasks,deathFeedback(before,events)]);
}
async function projectileFeedback(before,from,targets){
    if(!motionCurrent(before)||!from)return;
    await Promise.all([...new Set(targets)].map(async ref=>{
        const to=before.cards[ref]||before.after.cards[ref];if(!to||ref===from.ref)return;
        const projectile=setFx(effectNode('fx-projectile',from),'projectile',ref);
        try{await animateElement(projectile,[{transform:'translate(-50%,-50%) scale(.4)',opacity:0},{opacity:1,offset:.12},{transform:`translate(calc(-50% + ${to.x-from.x}px),calc(-50% + ${to.y-from.y}px)) scale(1.15)`,opacity:1}],{duration:210,easing:'ease-in'});}finally{projectile.remove();}
    }));
}
async function animateOutcome(before,data,a,after){
    if(!motionCurrent(before))return;
    const effects=[],events=recentEvents(before,data),operation=before.fx.action;
    const transfer=(at,face,from,kind,options={})=>{
        const visibility=at.el.style.visibility;at.el.style.visibility='hidden';before.fx.moved.add(at.ref);
        effects.push(flyCard(before,face,from,at,kind,options).finally(()=>{at.el.style.visibility=visibility;}));
    };
    if(operation?.kind==='hand'&&operation.operation!=='trade'){
        const at=after.cards[operation.ref],deck=after.decks[operation.player];
        if(at&&deck)transfer(at,at,deck,operation.operation+'-return',{reveal:!at.back});
        else if(deck&&after.hands[operation.player]){
            const back={...deck,zone:'hand',back:true};effects.push(flyCard(before,back,deck,after.hands[operation.player],operation.operation+'-return'));
        }
    }
    const draws=new Set(events.filter(e=>e.kind==='card_drawn').map(e=>e.target?.ref).filter(Boolean));
    const additions=new Map(events.filter(e=>['card_added_to_hand','card_moved_to_hand','card_returned'].includes(e.kind)).map(e=>[e.target?.ref,e]));
    let drawIndex=0;
    for(const event of events.filter(e=>e.kind==='card_burned')){
        const deck=after.decks[event.player_id],hand=after.hands[event.player_id];if(!deck||!hand)continue;
        const ref=event.target?.ref,cid=event.target?.card_id;
        const face={...deck,zone:'hand',naturalWidth:90,naturalHeight:126,back:!cid,
            face:cid?visualFace(card({ref:'cosmetic',card_id:cid,kind:'unknown',zone:'hand'}).querySelector('.card')):null};
        effects.push((async()=>{
            await flyCard(before,face,deck,{...hand,width:90,height:126},'burn',{reveal:!!cid,ref});
            if(!motionCurrent(before))return;
            const ash=setFx(effectNode('fx-burn',hand,'卡牌被烧毁'),'burn-ash',ref);
            await animateElement(ash,[{transform:'translate(-50%,-50%) scale(.7)',opacity:1},{transform:'translate(-50%,-80%) scale(1.3)',opacity:0}],{duration:190}).finally(()=>ash.remove());
        })());
    }
    for(const [ref,at] of Object.entries(after.cards)){
        const previous=before.cards[ref],c=after.entities[ref],old=before.entities[ref];
        if(at.zone==='hand'&&!before.fx.moved.has(ref)){
            if(draws.has(ref)){
                transfer(at,at,after.decks[at.owner],'draw',{reveal:!at.back,delay:Math.min(drawIndex++*35,105)});
            }else if(previous?.zone==='board'){
                transfer(at,at.back?{...previous,back:false}:at,previous,'return',{flip:at.back});
            }else if(!previous&&additions.has(ref)){
                const event=additions.get(ref),from=before.cards[event.source?.ref]||after.cards[event.source?.ref]||after.hands[at.owner];
                transfer(at,at,{...from,width:at.width*.35,height:at.height*.35},'created-card');
            }
        }
        if(at.zone==='board'&&(!previous||previous.zone!=='board')){
            effects.push(animateElement(at.el,[{transform:'translateY(-10px) scale(.7)',opacity:.3},{transform:'translateY(2px) scale(1.05)',opacity:1,offset:.7},{transform:'scale(1)',opacity:1}],{duration:240}));
            const ring=setFx(effectNode('fx-summon-ring',at),'summon',ref);
            effects.push(animateElement(ring,[{transform:'translate(-50%,-50%) scale(.3)',opacity:.9},{transform:'translate(-50%,-50%) scale(1.35)',opacity:0}],{duration:280}).finally(()=>ring.remove()));
        }else if(previous&&!before.fx.moved.has(ref)){
            const dx=previous.x-at.x,dy=previous.y-at.y;
            if(Math.hypot(dx,dy)>2){
                const el=at.el.closest('.entity-wrap')||at.el,base=getComputedStyle(el).transform;
                effects.push(animateElement(el,[{transform:`translate(${dx}px,${dy}px) ${base==='none'?'':base}`},{transform:base}],{duration:210}));
            }
        }
        if(c&&old&&c.card_id!==old.card_id&&at.zone==='board')effects.push(animateElement(at.el,[{filter:'brightness(2)',transform:'scale(.8) rotateY(70deg)'},{filter:'brightness(1)',transform:'scale(1) rotateY(0deg)'}],{duration:240}));
        else if(c&&old&&(c.attack!==old.attack||c.max_health!==old.max_health))effects.push(animateElement(at.el,[{filter:'brightness(1)'},{filter:'brightness(1.8)',offset:.3},{filter:'brightness(1)'}],{duration:230}));
    }
    if(data.observation.turn!==before.observation.turn){
        const banner=setFx(effectNode('fx-turn-banner',{x:0,y:0},data.observation.active_player===data.seat?'你的回合':'对手回合'),'turn');
        // The banner and numbers are cosmetic; they do not hold the input lock.
        void animateElement(banner,[{opacity:0,transform:'translate(-50%,-50%) scale(.85)'},{opacity:1,transform:'translate(-50%,-50%) scale(1)',offset:.2},{opacity:1,offset:.6},{opacity:0,transform:'translate(-50%,-50%) scale(1.05)'}],{duration:480}).finally(()=>banner.remove());
    }
    await Promise.all(effects);
}
