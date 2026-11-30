from sqlalchemy.ext.asyncio import AsyncSession

from app.models.company import Companies

class CompanyRepository:
    async def create_company(
        self,
        session: AsyncSession,
        *,
        name:str,
        slug:str,
        website:str|None=None,
        logo_url:str|None=None,
        description:str|None=None,
        industry:str|None=None,
        founded_year:int|None=None,
        size_range:str|None=None,
        is_active:int=1,
    ) -> Companies:
        company = Companies(
            name=name,
            slug=slug,
            website=website,
            logo_url=logo_url,
            description=description,
            industry=industry,
            founded_year=founded_year,
            size_range=size_range,
            is_active=is_active
        )
        session.add(company)
        await session.flush()
        return company