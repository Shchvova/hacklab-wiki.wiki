
import xml.etree.ElementTree
import re
import urllib.request
import urllib.parse
import os.path

outDir = './'

fr = re.compile(r"(?:\[\[)?File:(.+?)(?:\]\]|$)", flags=re.MULTILINE)
directUrlBase = 'https://hacklab.kiev.ua/w/index.php/Special:Redirect/file/'

hr = re.compile(r"(?P<hl>=+)\s?(.+?)\s*(?P=hl)")

def processImage(m):
	g = m.group(1)
	img = g.split('|')[0].strip()
	out = '![](' + urllib.parse.quote(img) + ')'
	return out

def processLinksInternal(m):
	g = m.group(1)
	return f"[{g}]({urllib.parse.quote(g)})"

def processLinksExternal(m):
	g = m.group(2).split(' ', 1)
	if len(g) == 2:
		return f"{m.group(1)}[{g[1]}]({g[0]}){m.group(3)}"
	else:
		return m.group(0)

def processHeader(m):
	ret = len(m.group(1))*"#" + ' ' + m.group(2)
	return ret

def processStyle(m):
	return re.sub(r'\| (.+)', r'\1', m.group(1))

root = xml.etree.ElementTree.parse('HacklabKyiv.wiki-20210109193403.xml').getroot()
pages = root.findall('page')
for p in pages:
	title = p.find('title').text
	body = p.findall('revision')[-1].find('text').text
	print(title)
	for f in fr.findall(body):
		fname = f.split('|')[0].strip()
		outName = outDir + fname
		if not os.path.exists(outName):
			print('Downloading image', fname)
			url = directUrlBase + urllib.parse.quote(fname)
			response = urllib.request.urlopen(url)
			data = response.read()
			with open(outName, "wb") as f:
				f.write(data)
	body = fr.sub(processImage, body)
	body = re.sub(r'^{\|style.+\n((?:.+\n)+)?\|}', processStyle, body, flags=re.MULTILINE)
	body = re.sub(r'^#\*\s*(.+)', r'    * \1', body, flags=re.MULTILINE)
	body = re.sub(r'^#\s*(.+)', r'1. \1', body, flags=re.MULTILINE)
	body = re.sub(r'^\*\*\s*(.+)', r'    * \1', body, flags=re.MULTILINE)
	body = re.sub(r'^\*\s*(.+)', r'* \1', body, flags=re.MULTILINE)
	body = re.sub(r'</?gallery>', "", body)
	body = hr.sub(processHeader, body)
	body = re.sub(r'\[\[(.+?)\]\]', processLinksInternal, body)
	body = re.sub(r'([^!])\[(.+?)\]([^(])', processLinksExternal, body)
	
	with open(outDir + title + ".md", "w", encoding='utf-8', newline='\n') as f:
		f.write(body)
	print()

