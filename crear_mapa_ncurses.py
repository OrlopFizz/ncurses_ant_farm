import struct
if __name__ == "__main__":
    mapa = """;   ;   ;   ;   ;   ;
;   ;   ;   ;   ;   ;
;   ;   @   T   T   T
T   ;   T   T   T   ;
T   ;   ;   T   ;   ;
;   ;   ;   ;   ;   ;"""
    file = open("mapa_1.bin", 'wb')
    file.write(bytes(mapa, encoding="UTF-8"))
    file.close()
    print("mapa creado")