import { ComponentFixture, TestBed } from '@angular/core/testing';

import { SimilarTicketAnalysisComponent } from './similar-ticket-analysis.component';

describe('SimilarTicketAnalysisComponent', () => {
  let component: SimilarTicketAnalysisComponent;
  let fixture: ComponentFixture<SimilarTicketAnalysisComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [SimilarTicketAnalysisComponent]
    })
    .compileComponents();
    
    fixture = TestBed.createComponent(SimilarTicketAnalysisComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
