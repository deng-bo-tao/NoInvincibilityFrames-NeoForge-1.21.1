execute if entity @e[type=minecraft:zombie,tag=iframes_test] run kill @e[type=minecraft:zombie,tag=iframes_test]
summon minecraft:zombie 0 100 0 {NoAI:1b,Tags:["iframes_test"]}
data get entity @e[type=minecraft:zombie,tag=iframes_test,limit=1] Health