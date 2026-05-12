import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


class URLParser:
    """URL 网页内容解析器"""

    @staticmethod
    def parse(url, timeout=10):
        """
        从 URL 抓取网页内容

        Args:
            url: 网页 URL
            timeout: 请求超时时间（秒）

        Returns:
            str: 提取的文本内容
        """
        try:
            # 发送 HTTP 请求
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            # 解析 HTML
            soup = BeautifulSoup(response.content, 'html.parser')

            # 移除脚本和样式标签
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            # 提取主要内容
            main_content = soup.find('article') or soup.find('main') or soup.body

            if main_content:
                text = main_content.get_text(separator='\n', strip=True)
            else:
                text = soup.get_text(separator='\n', strip=True)

            # 清理多余的空行
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            return '\n\n'.join(lines)

        except requests.RequestException as e:
            raise Exception(f"URL 请求失败: {str(e)}")
        except Exception as e:
            raise Exception(f"URL 解析失败: {str(e)}")

    @staticmethod
    def parse_with_metadata(url, timeout=10):
        """
        从 URL 抓取网页内容和元数据

        Args:
            url: 网页 URL
            timeout: 请求超时时间（秒）

        Returns:
            dict: 包含标题、内容和元数据的字典
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # 提取标题
            title = soup.title.string if soup.title else urlparse(url).netloc

            # 提取描述
            description = ''
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                description = meta_desc.get('content', '')

            # 移除不需要的标签
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()

            # 提取主要内容
            main_content = soup.find('article') or soup.find('main') or soup.body
            if main_content:
                text = main_content.get_text(separator='\n', strip=True)
            else:
                text = soup.get_text(separator='\n', strip=True)

            # 清理多余的空行
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            content = '\n\n'.join(lines)

            return {
                'title': title,
                'description': description,
                'content': content,
                'url': url
            }

        except requests.RequestException as e:
            raise Exception(f"URL 请求失败: {str(e)}")
        except Exception as e:
            raise Exception(f"URL 解析失败: {str(e)}")
