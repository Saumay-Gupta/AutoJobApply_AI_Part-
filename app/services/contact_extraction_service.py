import re
import phonenumbers


class ContactExtractionService:

    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

    def extract_contacts(self, text: str) -> dict:

        # Extract email addresses
        emails = re.findall(
            self.EMAIL_PATTERN,
            text
        )

        # Remove duplicate emails
        emails = list(dict.fromkeys(
            email.lower() for email in emails
        ))

        # Extract phone numbers
        phone_numbers = []

        for match in phonenumbers.PhoneNumberMatcher(
            text,
            "IN"
        ):
            number = match.number

            if phonenumbers.is_valid_number(number):
                formatted_number = phonenumbers.format_number(
                    number,
                    phonenumbers.PhoneNumberFormat.E164
                )

                if formatted_number not in phone_numbers:
                    phone_numbers.append(formatted_number)

        # Prepare response
        if not emails and not phone_numbers:
            message = "No contact information provided."
        else:
            message = None

        return {
            "emails": emails,
            "phone_numbers": phone_numbers,
            "message": message
        }


contact_service = ContactExtractionService()
