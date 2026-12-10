import os
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from typing import Dict, List

def main() -> List[Dict[str, str]] :
    list_div=[]

    for filename in os.listdir('source'):
        try:
            if filename.startswith(__name__.split('.')[-1]+'-'):
                html_doc='source/'+filename
                file=open(html_doc,'r')
                soup=BeautifulSoup(file,'html.parser')
                for li in soup.select('ul.cards > li'):
                    a = li.find('a')
                    if a is None:
                        continue
                    title = a.text.strip()
                    meta = li.find('span', {"class": "meta"})
                    description = meta.text.strip() if meta else ''
                    link = urlparse(a['href']).path
                    list_div.append({"title" : title, "description" : description, 'link': link, 'slug': filename})
                file.close()
        except:
            print("Failed during : " + filename)
            pass
    print(list_div)
    return list_div
