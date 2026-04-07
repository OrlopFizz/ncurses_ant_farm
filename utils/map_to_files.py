import xml.etree.ElementTree as ET

#read a graphical objects file and turn it into an xml positions list
if __name__ == "__main__":
    file = open(r"C:\Users\Alejandro\Documents\python_scripts\prueba_AI_ncurses\utils\mapa_completo.txt", 'r')
    out_file = open(r"C:\Users\Alejandro\Documents\python_scripts\prueba_AI_ncurses\utils\xml_objects_complete.xml", 'w')
    xml_document = ET.Element('objects')
    
    current_y = 0
    current_line = file.readline()
    while current_line != '':
        current_x = 0
        line_split = current_line.split('   ')
        for object in line_split:
            object = object.strip()
            if object != '0':
                print(f"object {object} found in [{current_x}, {current_y}]")
                #create object
                object_element = ET.SubElement(xml_document, 'object')
                
                sprite_element = ET.SubElement(object_element, 'sprite')
                sprite_element.text = object
                
                pos_x_element = ET.SubElement(object_element, 'pos_x')
                pos_x_element.text = str(current_x)
                
                pos_y_element = ET.SubElement(object_element, 'pos_y')
                pos_y_element.text = str(current_y)
            current_x += 1
        current_line = file.readline()
        current_y += 1
    out_file.write(str(ET.tostring(xml_document, encoding='unicode')))
    out_file.close()
    file.close()