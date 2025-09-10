from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def send_order_success_email(user, order, items):
    """
    Sends a styled HTML email to the user after successful order placement.
    """
    try:
        subject = f"Order Confirmation #{order.id} - Aurora Cadence"
        from_email = settings.DEFAULT_FROM_EMAIL
        to_email = [user.email]

        # Plain text version
        text_content = f"""
        Thank you for your order, {user.first_name or user.username}!
        
        Order Details:
        Order ID: {order.id}
        Payment ID: {order.payment_id}
        Total Amount: ₹{order.total_price}
        
        Your order has been confirmed and will be shipped soon.
        """

        # HTML version
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #ffa500; color: white; padding: 20px; text-align: center; }}
                .order-details {{ margin: 20px 0; }}
                .product-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                .product-table th, .product-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                .footer {{ text-align: center; margin-top: 20px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Order Confirmation</h1>
                </div>
                
                <div class="order-details">
                    <h2>Thank you for your order, {user.first_name or user.username}!</h2>
                    <p><strong>Order ID:</strong> {order.id}</p>
                    <p><strong>Payment ID:</strong> {order.payment_id}</p>
                    <p><strong>Total Amount:</strong> ₹{order.total_price}</p>
                </div>

                <table class="product-table">
                    <tr>
                        <th>Product</th>
                        <th>Quantity</th>
                        <th>Price</th>
                    </tr>
                    {''.join(f'''
                    <tr>
                        <td>{item.product.name}</td>
                        <td>{item.quantity}</td>
                        <td>₹{item.discount_price_at_time}</td>
                    </tr>
                    ''' for item in items)}
                </table>

                <div class="footer">
                    <p>Thank you for shopping with Aurora Cadence!</p>
                    <a href="https://auroracadence.com">Visit our website </a>
                </div>
            </div>
        </body>
        </html>
        """

        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=from_email,
            to=to_email
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
            
        return True

    except Exception as e:
        logger.error(f"Failed to send order confirmation email: {str(e)}")
        return False
    



from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.urls import reverse
from django.contrib.sites.shortcuts import get_current_site
import logging

logger = logging.getLogger(__name__)

# ...existing code...

def send_stock_notification_email(user, product, request=None):
    """
    Sends an email notification when a product is back in stock
    """
    try:
        subject = f"{product.name} is back in stock! - Aurora Cadence"
        from_email = settings.DEFAULT_FROM_EMAIL
        to_email = [user.email]

        # Get domain
        if request:
            domain = request.build_absolute_uri('/').rstrip('/')
        else:
            domain = f"http://{settings.ALLOWED_HOSTS[0]}"

        # Product image and detail URLs
        product_image_url = f"{domain}{product.image.url}"
        product_detail_url = f"{domain}{reverse('product_details', args=[product.id])}"

        # HTML version
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #ffa500, #ff8c00); color: white; padding: 20px; text-align: center; border-radius: 10px; }}
                .product-info {{ margin: 20px 0; text-align: center; }}
                .product-image {{ width: 200px; height: 200px; object-fit: cover; border-radius: 10px; }}
                .cta-button {{ display: inline-block; padding: 12px 25px; background-color: #ffa500; color: white; text-decoration: none; border-radius: 5px; margin-top: 20px; }}
                .footer {{ text-align: center; margin-top: 20px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Great News!</h1>
                </div>
                
                <div class="product-info">
                    <h2>{product.name} is back in stock!</h2>
                    <img src="{product_image_url}" alt="{product.name}" class="product-image">
                    <p>Price: ₹{product.discount_price}</p>
                    <p>Don't miss out - order now while stocks last!</p>
                    
                    <a href="{product_detail_url}" class="cta-button">
                        View Product
                    </a>
                </div>

                <div class="footer">
                    <p>Thank you for shopping with Aurora Cadence!</p>
                </div>
            </div>
        </body>
        </html>
        """

        # Plain text version
        text_content = f"""
        Great News! {product.name} is back in stock!
        
        Price: ₹{product.discount_price}
        
        Don't miss out - order now while stocks last!
        
        View Product: {product_detail_url}
        """

        # Create email
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=from_email,
            to=to_email
        )
        email.attach_alternative(html_content, "text/html")
        email.send()
        
        logger.info(f"Stock notification email sent to {user.email} for product {product.name}")
        return True

    except Exception as e:
        logger.error(f"Failed to send stock notification email: {str(e)}")
        return False


