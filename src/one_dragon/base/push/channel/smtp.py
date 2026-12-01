import smtplib
import html
from email.header import Header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.utils import formataddr

from cv2.typing import MatLike

from one_dragon.base.operation.notify_pool import NotifyPoolItem
from one_dragon.base.push.push_channel import PushChannel
from one_dragon.base.push.push_channel_config import PushChannelConfigField, FieldTypeEnum
from one_dragon.utils.log_utils import log


class Smtp(PushChannel):
    """SMTP邮件推送渠道"""

    def __init__(self):
        """初始化SMTP邮件推送渠道"""
        config_schema = [
            PushChannelConfigField(
                var_suffix="SERVER",
                title="Mail Server",
                icon="MESSAGE",
                field_type=FieldTypeEnum.TEXT,
                placeholder="smtp.exmail.qq.com:465",
                required=True
            ),
            PushChannelConfigField(
                var_suffix="SSL",
                title="Use SSL",
                icon="PEOPLE",
                field_type=FieldTypeEnum.COMBO,
                options=["true", "false"],
                default="true",
                required=True
            ),
            PushChannelConfigField(
                var_suffix="STARTTLS",
                title="Use STARTTLS",
                icon="PEOPLE",
                field_type=FieldTypeEnum.COMBO,
                options=["true", "false"],
                default="false",
                required=True
            ),
            PushChannelConfigField(
                var_suffix="EMAIL",
                title="Sender/Recipient Email",
                icon="CLOUD",
                field_type=FieldTypeEnum.TEXT,
                placeholder="Mail will be sent to yourself",
                required=True
            ),
            PushChannelConfigField(
                var_suffix="PASSWORD",
                title="Login Password",
                icon="CLOUD",
                field_type=FieldTypeEnum.TEXT,
                placeholder="SMTP login password, may also be a special authorization code",
                required=True
            ),
            PushChannelConfigField(
                var_suffix="NAME",
                title="Sender/Recipient Name",
                icon="CLOUD",
                field_type=FieldTypeEnum.TEXT,
                placeholder="Anything you like",
                required=False
            )
        ]

        PushChannel.__init__(
            self,
            channel_id='SMTP',
            channel_name='SMTP邮件',
            config_schema=config_schema
        )

    def push(
        self,
        config: dict[str, str],
        title: str,
        content: str,
        image: MatLike | None = None,
        proxy_url: str | None = None,
    ) -> tuple[bool, str]:
        """
        推送消息到SMTP邮件

        Args:
            config: 配置字典，包含 SERVER、SSL、STARTTLS、EMAIL、PASSWORD 和 NAME
            title: 消息标题
            content: 消息内容
            image: 图片数据
            proxy_url: 代理地址

        Returns:
            tuple[bool, str]: 是否成功、错误信息
        """
        try:
            # 验证配置
            ok, msg = self.validate_config(config)
            if not ok:
                return False, msg

            server = config.get('SERVER', '')
            use_ssl = config.get('SSL', 'true').lower() == 'true'
            use_starttls = config.get('STARTTLS', 'false').lower() == 'true'
            email = config.get('EMAIL', '')
            password = config.get('PASSWORD', '')
            name = config.get('NAME', 'OneDragon')

            # 创建邮件消息
            if image is not None:
                message = MIMEMultipart('related')
                # 转换为HTML
                html_content = '<p>{}</p>'.format(html.escape(content).replace("\n", "<br>\n"))

                # 图片内嵌
                img_data = self.image_to_bytes(image)
                if img_data is not None:
                    img_part = MIMEImage(img_data.getvalue())
                    img_part.add_header('Content-ID', '<screenshot>')
                    img_part.add_header('Content-Disposition', 'inline', filename='screenshot.jpg')
                    message.attach(img_part)
                    html_content += '<br><img src="cid:screenshot">'

                # 附加HTML部分
                text_part = MIMEText(html_content, "html", "utf-8")
                message.attach(text_part)
            else:
                message = MIMEText(content, "plain", "utf-8")

            message["From"] = formataddr(
                (Header(name, "utf-8").encode(),
                 email)
            )
            message["To"] = formataddr(
                (Header(name, "utf-8").encode(),
                 email)
            )
            message["Subject"] = Header(title, "utf-8")

            # 解析服务器地址和端口
            host, port = server.split(":")
            port_int = int(port) if port else None
            # 连接SMTP服务器并发送邮件
            smtp_server = (
                smtplib.SMTP_SSL(host, port_int) if use_ssl
                else smtplib.SMTP(host, port_int)
            )

            try:
                # 使用STARTTLS（如果配置了）
                if use_starttls and not use_ssl:
                    smtp_server.starttls()

                # 登录
                smtp_server.login(email, password)

                # 发送邮件
                smtp_server.sendmail(
                    email,
                    email,
                    message.as_bytes()
                )

                return True, "SMTP email notification sent"

            except Exception as e:
                log.error('SMTP email notification error', exc_info=True)
                return False, f"SMTP email notification error: {str(e)}"

            finally:
                smtp_server.close()

        except Exception as e:
            log.error('SMTP email notification error', exc_info=True)
            return False, f"SMTP email notification error: {str(e)}"

    def validate_config(self, config: dict[str, str]) -> tuple[bool, str]:
        """
        验证SMTP配置

        Args:
            config: 配置字典

        Returns:
            tuple[bool, str]: 验证是否通过、错误信息
        """
        server = config.get('SERVER', '')
        use_ssl = config.get('SSL', 'true').lower()
        use_starttls = config.get('STARTTLS', 'false').lower()
        email = config.get('EMAIL', '')
        password = config.get('PASSWORD', '')

        if not server.strip():
            return False, "Mail server cannot be empty"

        if use_ssl not in ["true", "false"]:
            return False, "SSL setting must be true or false"

        if use_starttls not in ["true", "false"]:
            return False, "STARTTLS setting must be true or false"

        if not email.strip():
            return False, "Sender/recipient email cannot be empty"

        # 简单的邮箱格式验证
        if "@" not in email or "." not in email.split("@")[-1]:
            return False, "Invalid email format"

        if not password.strip():
            return False, "Login password cannot be empty"

        # 检查服务器格式
        if ":" not in server:
            return False, "Invalid mail server format, it must include a port (e.g. smtp.exmail.qq.com:465)"

        try:
            host, port = server.split(":")
            port_int = int(port)
            if port_int < 1 or port_int > 65535:
                return False, "Port must be between 1 and 65535"
        except ValueError:
            return False, "Port must be a number"

        return True, "Config validation passed"

    def push_merged(
        self,
        config: dict[str, str],
        title: str,
        items: list[NotifyPoolItem],
        proxy_url: str | None = None,
    ) -> tuple[bool, str]:
        """
        推送合并消息到SMTP邮件，使用 <hr> 分隔每条消息

        Args:
            config: 配置字典
            title: 邮件标题
            items: 消息列表
            proxy_url: 代理地址

        Returns:
            tuple[bool, str]: 是否成功、错误信息
        """
        try:
            ok, msg = self.validate_config(config)
            if not ok:
                return False, msg

            server = config.get('SERVER', '')
            use_ssl = config.get('SSL', 'true').lower() == 'true'
            use_starttls = config.get('STARTTLS', 'false').lower() == 'true'
            email_addr = config.get('EMAIL', '')
            password = config.get('PASSWORD', '')
            name = config.get('NAME', 'OneDragon')

            message = MIMEMultipart('related')

            html_parts: list[str] = []
            img_attachments: list[MIMEImage] = []
            img_idx = 0

            for item in items:
                part_html = '<p>{}</p>'.format(html.escape(item.content).replace('\n', '<br>\n'))
                if item.image is not None:
                    cid = f'screenshot_{img_idx}'
                    img_data = self.image_to_bytes(item.image)
                    if img_data is not None:
                        img_part = MIMEImage(img_data.getvalue())
                        img_part.add_header('Content-ID', f'<{cid}>')
                        img_part.add_header('Content-Disposition', 'inline', filename=f'{cid}.jpg')
                        img_attachments.append(img_part)
                        part_html += f'<br><img src="cid:{cid}">'
                        img_idx += 1
                html_parts.append(part_html)

            full_html = '<hr>\n'.join(html_parts)
            text_part = MIMEText(full_html, 'html', 'utf-8')
            message.attach(text_part)
            for img in img_attachments:
                message.attach(img)

            message['From'] = formataddr(
                (Header(name, 'utf-8').encode(), email_addr)
            )
            message['To'] = formataddr(
                (Header(name, 'utf-8').encode(), email_addr)
            )
            message['Subject'] = Header(title, 'utf-8')

            host, port = server.split(':')
            port_int = int(port) if port else None
            smtp_server = (
                smtplib.SMTP_SSL(host, port_int) if use_ssl
                else smtplib.SMTP(host, port_int)
            )

            try:
                if use_starttls and not use_ssl:
                    smtp_server.starttls()
                smtp_server.login(email_addr, password)
                smtp_server.sendmail(email_addr, email_addr, message.as_bytes())
                return True, 'SMTP combined email notification sent'
            except Exception as e:
                log.error('SMTP combined email notification error', exc_info=True)
                return False, f'SMTP combined email notification error: {str(e)}'
            finally:
                smtp_server.close()

        except Exception as e:
            log.error('SMTP combined email notification error', exc_info=True)
            return False, f'SMTP combined email notification error: {str(e)}'
