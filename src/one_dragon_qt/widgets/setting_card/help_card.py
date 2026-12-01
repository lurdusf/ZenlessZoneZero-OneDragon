from qfluentwidgets import FluentIcon, HyperlinkCard
from one_dragon.utils.i18_utils import gt


class HelpCard(HyperlinkCard):
    def __init__(self,
                 url: str = '',
                 text: str = 'View Guide',
                 title: str = 'Instructions',
                 content: str = 'Read the guide before using or asking questions',
                 parent=None):
        super().__init__(url, text, FluentIcon.HELP, gt(title), gt(content), parent)
        self.setFixedHeight(50)
        if not url:
            self.linkButton.setVisible(False)